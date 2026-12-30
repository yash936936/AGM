# SPDX-License-Identifier: Apache-2.0
"""Per-session API tokens.

A token is issued by a key-file identity for one session. Only its SHA-256 is
stored. It can never exceed its issuer: scopes are intersected with the
issuer's *current* scopes, trust is capped at ``trusted_agent``, and it stops
working when the session closes, the token expires, or the issuer key is
removed. It keeps the issuer's writer_id, so opening more sessions cannot be
used to "independently" corroborate the same writer's claims.
"""
from __future__ import annotations

import json
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from .config import KeyIdentity, key_digest
from .models import Ctx

TOKEN_PREFIX = "agms_"
SESSION_SCOPES = ("memory:read", "memory:write", "memory:delete")
DEFAULT_SESSION_SCOPES = ("memory:read", "memory:write")
DEFAULT_TTL_HOURS = 24 * 7
MAX_TTL_HOURS = 24 * 90
_TIER_ORDER = ("untrusted", "trusted_agent")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS agm_session_tokens (
    session_id TEXT PRIMARY KEY,
    token_hash TEXT NOT NULL UNIQUE,
    parent_hash TEXT NOT NULL,
    scopes_json TEXT NOT NULL,
    expires_at TEXT NOT NULL
)
"""


def _iso(value: datetime) -> str:
    return value.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def ensure_token_schema(conn) -> None:
    conn.execute(_SCHEMA)
    conn.commit()


def check_token_request(issuer: KeyIdentity, scopes: list[str] | None, ttl_hours: int) -> list[str]:
    """Validate before anything is written; returns the scopes to grant."""
    if scopes is None:
        wanted = [s for s in DEFAULT_SESSION_SCOPES if issuer.allows(s)]
    else:
        wanted = sorted(set(scopes))
    if not wanted or any(s not in SESSION_SCOPES for s in wanted):
        raise ValueError("session scopes must be a non-empty subset of memory:read/write/delete")
    if not all(issuer.allows(s) for s in wanted):
        raise PermissionError("A session token cannot have more scopes than the key creating it.")
    if not 1 <= ttl_hours <= MAX_TTL_HOURS:
        raise ValueError(f"ttl_hours must be between 1 and {MAX_TTL_HOURS}")
    return wanted


def issue_token(conn, issuer: KeyIdentity, session_id: str, scopes: list[str], ttl_hours: int) -> dict[str, object]:
    token = TOKEN_PREFIX + secrets.token_urlsafe(32)
    expires = _iso(datetime.now(timezone.utc) + timedelta(hours=ttl_hours))
    conn.execute(
        "INSERT INTO agm_session_tokens VALUES (?, ?, ?, ?, ?)",
        (session_id, key_digest(token), _parent_hash(issuer), json.dumps(scopes), expires),
    )
    conn.commit()
    return {"token": token, "scopes": scopes, "expires_at": expires}


def _parent_hash(identity: KeyIdentity) -> str:
    return identity.key_hash or key_digest(identity.api_key)


def resolve_token(conn, registry, candidate: str) -> tuple[KeyIdentity, str] | None:
    """Return (identity, session_id) for a live token, otherwise None."""
    if not candidate.startswith(TOKEN_PREFIX):
        return None
    row = conn.execute(
        """SELECT t.session_id, t.parent_hash, t.scopes_json, t.expires_at,
                  s.tenant, s.project, s.writer_id, s.label
           FROM agm_session_tokens t JOIN agm_sessions s ON s.id = t.session_id
           WHERE t.token_hash = ? AND s.status = 'active'""",
        (key_digest(candidate),),
    ).fetchone()
    if row is None or row["expires_at"] <= _iso(datetime.now(timezone.utc)):
        return None
    parent = next((i for i in registry.identities if _parent_hash(i) == row["parent_hash"]), None)
    if parent is None:
        return None
    scopes = frozenset(s for s in json.loads(row["scopes_json"]) if parent.allows(s))
    tier = parent.ctx.tier if parent.ctx.tier in _TIER_ORDER else "trusted_agent"
    ctx = Ctx(tenant_id=row["tenant"], writer_id=row["writer_id"], tier=tier, project=row["project"],
              agent=row["label"] or str(uuid.UUID(row["session_id"][2:]))[:8])
    return KeyIdentity(api_key="", ctx=ctx, scopes=scopes), row["session_id"]
