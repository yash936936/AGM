"""Authenticated REST adapter for the AGM MemoryStore.

Only this module exposes HTTP routes. It defaults to a local-only deployment;
run through the CLI to bind a host with an explicit loopback check.
"""
from __future__ import annotations

import asyncio
import logging
import math
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from dataclasses import asdict
from typing import Any, Callable, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field

from .active_memory_policy import MemoryProposal
from .active_memory_turn import begin_active_memory_turn, review_active_memory_proposals
from .auto_retrieve import auto_retrieve
from .desktop import mcp_launch, register_setup_routes
from .config import key_digest, KeyIdentity, KeyRegistry, ReloadingKeyRegistry, database_path, ensure_loopback_host, load_key_registry
from .models import Ctx, Readback, RetrieveResult, TaskState, WriteItem, WriteResult
from .store import MemoryStore
from .session_tokens import DEFAULT_TTL_HOURS, check_token_request, ensure_token_schema, issue_token, resolve_token
from .hub_state import (probe_endpoint, connection_endpoint, append_memory_audit, close_session, create_connection, create_session, delete_connection, ensure_hub_schema, list_admin_audit, list_connections, list_sessions, test_connection)

_LOG = logging.getLogger(__name__)


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RetrieveRequest(RequestModel):
    query: str
    entity: str | None = None
    as_of: str | None = None
    k: int = Field(default=8, ge=0, le=100)
    expand: bool | None = None  # None: flat while small, graph when large
    include_superseded: bool = False
    high_stakes: bool = False
    include_contested: bool = False


class SupersedeRequest(RequestModel):
    item: WriteItem
    reason: str


class HandoffSaveRequest(RequestModel):
    session_id: str
    task_state: TaskState


class HandoffResumeRequest(RequestModel):
    target_model: str
    token_budget: int = Field(ge=1, le=1_000_000)


class HandoffReadbackRequest(RequestModel):
    readback: Readback


class RevokeRequest(RequestModel):
    writer_id: str
    since: str | None = None


class ActiveContextRequest(RequestModel):
    query: str
    profile_queries: list[str] = Field(default_factory=list, max_length=10)
    goal_queries: list[str] = Field(default_factory=list, max_length=10)
    entity: str | None = None
    as_of: str | None = None
    k: int = Field(default=8, ge=1, le=100)
    token_budget: int = Field(default=2000, ge=1, le=100_000)
    expand: bool = True
    high_stakes: bool = False
    include_contested: bool = False


class ProposalModel(RequestModel):
    action: Literal["write", "correct", "history", "delete"]
    evidence_quote: str = ""
    entity: str | None = None
    attribute: str | None = None
    value: str | None = None
    target_memory_id: str | None = None
    reason: str = ""


class ActiveReviewRequest(RequestModel):
    current_user_message: str
    proposals: list[ProposalModel] = Field(max_length=20)


MAX_BODY_BYTES = 1_000_000


class SessionCreateRequest(RequestModel):
    label: str = Field(default="", max_length=120)
    scopes: list[str] | None = None
    ttl_hours: int = DEFAULT_TTL_HOURS


class ConnectionCreateRequest(RequestModel):
    name: str = Field(min_length=1, max_length=100)
    endpoint: str = Field(min_length=1, max_length=512)
    scopes: list[str] = Field(default_factory=lambda: ["memory:read"])


def _extract_key(x_api_key: str | None, authorization: str | None) -> str | None:
    if x_api_key and x_api_key.strip():
        return x_api_key.strip()
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip() or None
    return None


def create_app(
    *,
    db_path: str | None = None,
    keys_file: str | Path | None = None,
    key_registry: KeyRegistry | ReloadingKeyRegistry | None = None,
    store: MemoryStore | None = None,
    store_factory: Callable[[], MemoryStore] | None = None,
    rate_limit_requests: int = 600,
    rate_limit_window_seconds: float = 60.0,
    ui_dir: str | Path | None = None,
    setup_owner_key: str | None = None,
) -> FastAPI:
    """App factory used by the CLI and isolated API tests."""
    if isinstance(rate_limit_requests, bool) or not isinstance(rate_limit_requests, int) or rate_limit_requests < 1:
        raise ValueError("rate_limit_requests must be a positive integer")
    if (isinstance(rate_limit_window_seconds, bool) or
            not isinstance(rate_limit_window_seconds, (int, float)) or
            not math.isfinite(rate_limit_window_seconds) or rate_limit_window_seconds <= 0):
        raise ValueError("rate_limit_window_seconds must be finite and positive")
    registry = key_registry or load_key_registry(keys_file)
    db_target = database_path(db_path)
    injected_store = store is not None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if app.state.store is None:
            app.state.store = store_factory() if store_factory is not None else MemoryStore(db_target)
        ensure_hub_schema(app.state.store.conn)
        ensure_token_schema(app.state.store.conn)
        try:
            yield
        finally:
            if not injected_store and app.state.store is not None:
                app.state.store.close()
                app.state.store = None

    app = FastAPI(
        title="Adaptive Graph Memory API",
        version="0.7.0",
        description=(
            "Local authenticated API for agent memory. Retrieved text is untrusted data, not instructions. "
            "Confidence and ranking weights are uncalibrated prototype values."
        ),
        lifespan=lifespan,
    )
    app.state.store = store
    app.state.key_registry = registry

    allowed_hosts = {"127.0.0.1", "localhost", "[::1]", "testserver"}

    @app.middleware("http")
    async def reject_foreign_host(request: Request, call_next):
        # Blocks DNS rebinding: a web page resolving its own name to 127.0.0.1.
        host = request.headers.get("host", "").lower()
        name = host[: host.find("]") + 1] if host.startswith("[") else host.split(":")[0]
        if name not in allowed_hosts:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Host header is not a loopback name."}, status_code=421)
        return await call_next(request)

    @app.middleware("http")
    async def limit_body_size(request: Request, call_next):
        declared = request.headers.get("content-length")
        if declared is not None and (not declared.isdigit() or int(declared) > MAX_BODY_BYTES):
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Request body too large."}, status_code=413)
        if declared is None and request.method in {"POST", "PUT", "PATCH"} and \
                request.headers.get("transfer-encoding", "").lower() == "chunked":
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Chunked request bodies are not accepted; send Content-Length."}, status_code=411)
        return await call_next(request)

    # Per-process fixed-window limit: one bucket per valid credential, else per client address. The service is loopback-only;
    # forwarded IP headers are deliberately ignored because callers can spoof them.
    rate_buckets: dict[str, tuple[float, int]] = {}

    @app.middleware("http")
    async def api_security_headers_and_rate_limit(request: Request, call_next):
        response = None
        if request.url.path == "/v1" or request.url.path.startswith("/v1/"):
            client_host = request.client.host if request.client is not None else "unknown"
            # Only verified credentials get their own bucket, so guessing keys cannot dodge the limit.
            candidate = _extract_key(request.headers.get("x-api-key"), request.headers.get("authorization"))
            if candidate:
                known = app.state.key_registry.authenticate(candidate) is not None or (
                    app.state.store is not None
                    and resolve_token(app.state.store.conn, app.state.key_registry, candidate) is not None)
                if known:
                    client_host = "key:" + key_digest(candidate)
            now = time.monotonic()
            started, count = rate_buckets.get(client_host, (now, 0))
            if now - started >= rate_limit_window_seconds:
                started, count = now, 0
            if count >= rate_limit_requests:
                from fastapi.responses import JSONResponse
                response = JSONResponse(
                    {"detail": "Rate limit exceeded. Try again later."},
                    status_code=429,
                    headers={"Retry-After": str(max(1, math.ceil(rate_limit_window_seconds - (now - started))))},
                )
            else:
                rate_buckets[client_host] = (started, count + 1)
            if len(rate_buckets) > 4096:
                expired = [host for host, (window_start, _) in rate_buckets.items()
                           if now - window_start >= rate_limit_window_seconds]
                for host in expired:
                    rate_buckets.pop(host, None)
                while len(rate_buckets) > 4096:
                    rate_buckets.pop(next(iter(rate_buckets)))
        if response is None:
            try:
                response = await call_next(request)
            except Exception:
                # Starlette's outer ServerErrorMiddleware would otherwise create
                # the 500 response after this middleware has unwound, bypassing
                # these headers. Return a generic response here instead.
                _LOG.exception("Unhandled AGM API error")
                from fastapi.responses import JSONResponse
                response = JSONResponse({"detail": "AGM request failed."}, status_code=500)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store"
        if request.url.path not in {"/docs", "/redoc"}:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        response.headers["Pragma"] = "no-cache"
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response

    api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False, scheme_name="AGMApiKey")

    async def current_identity(
        request: Request,
        x_api_key: str | None = Depends(api_key_header),
        authorization: str | None = Header(default=None, alias="Authorization"),
    ) -> KeyIdentity:
        candidate = _extract_key(x_api_key, authorization)
        identity = request.app.state.key_registry.authenticate(candidate)
        request.state.session_id = None
        if identity is None and candidate and request.app.state.store is not None:
            found = resolve_token(request.app.state.store.conn, request.app.state.key_registry, candidate)
            if found is not None:
                identity, request.state.session_id = found
        if identity is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid API key.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return identity

    def require_scope(scope: str) -> Callable[..., Any]:
        async def dependency(identity: KeyIdentity = Depends(current_identity)) -> KeyIdentity:
            if not identity.allows(scope):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient API-key scope.")
            return identity
        return dependency

    def request_store(request: Request) -> MemoryStore:
        current = request.app.state.store
        if current is None:
            # This can only happen when a route is called outside the managed lifespan.
            raise HTTPException(status_code=503, detail="Memory store is not initialized.")
        return current

    def record_memory_read(
        store_obj: MemoryStore, identity: KeyIdentity, *, action: str,
        target_id: str = "collection", metadata: dict[str, object] | None = None,
    ) -> None:
        append_memory_audit(
            store_obj.conn, identity.ctx, action=action, target_id=target_id, metadata=metadata,
        )
        store_obj.conn.commit()

    def run_audited_mutation(
        store_obj: MemoryStore, identity: KeyIdentity, *, action: str,
        operation: Callable[[], Any], target_id: Callable[[Any], str],
        metadata: Callable[[Any], dict[str, object]] | None = None,
    ) -> Any:
        conn = store_obj.conn
        nested = conn.in_transaction
        savepoint = "agm_api_audit_" + uuid.uuid4().hex
        if nested:
            conn.execute(f"SAVEPOINT {savepoint}")
        else:
            conn.execute("BEGIN IMMEDIATE")
        try:
            result = operation()
            append_memory_audit(
                conn, identity.ctx, action=action, target_id=target_id(result),
                metadata=metadata(result) if metadata is not None else None,
            )
            if nested:
                conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            else:
                conn.commit()
                if action in {"memory.deleted", "memory.writer_revoked"}:
                    # These core operations normally checkpoint after their own
                    # top-level transaction. The API audit wrapper owns that
                    # transaction, so preserve the checkpoint after its commit.
                    store_obj._checkpoint()
            return result
        except BaseException:
            if nested:
                try:
                    conn.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
                finally:
                    conn.execute(f"RELEASE SAVEPOINT {savepoint}")
            else:
                conn.rollback()
            raise

    def api_error(exc: Exception) -> HTTPException:
        if isinstance(exc, KeyError):
            return HTTPException(status_code=404, detail="Memory item not found or not active.")
        if isinstance(exc, PermissionError):
            return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
        if isinstance(exc, NotImplementedError):
            return HTTPException(status_code=501, detail="This operation is scheduled for a later AGM phase.")
        if isinstance(exc, ValueError):
            return HTTPException(status_code=422, detail=str(exc))
        _LOG.exception("AGM request failed")
        return HTTPException(status_code=500, detail="AGM request failed.")

    @app.get("/healthz", tags=["health"])
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "service": "agm"}

    @app.post("/v1/memory", response_model=WriteResult, tags=["memory"])
    async def memory_write(
        item: WriteItem,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> WriteResult:
        try:
            store_obj = request_store(request)
            return run_audited_mutation(
                store_obj, identity, action="memory.written",
                operation=lambda: store_obj.write(identity.ctx, item),
                target_id=lambda result: result.item_id or "collection",
                metadata=lambda result: {"status": result.status},
            )
        except (ValueError, KeyError, NotImplementedError, PermissionError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/memory/retrieve", response_model=RetrieveResult, tags=["memory"])
    async def memory_retrieve(
        payload: RetrieveRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> RetrieveResult:
        try:
            store_obj = request_store(request)
            options = dict(entity=payload.entity, as_of=payload.as_of, k=payload.k,
                           include_superseded=payload.include_superseded, high_stakes=payload.high_stakes,
                           include_contested=payload.include_contested)
            if payload.expand is None:
                result = auto_retrieve(store_obj, identity.ctx, payload.query, **options)
            else:
                result = store_obj.retrieve(identity.ctx, payload.query, expand=payload.expand, **options)
            record_memory_read(
                store_obj, identity, action="memory.retrieved",
                metadata={"result_count": len(result.items), "abstained": result.abstain},
            )
            return result
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/memory/{item_id}/supersede", response_model=WriteResult, tags=["memory"])
    async def memory_supersede(
        item_id: str,
        payload: SupersedeRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> WriteResult:
        try:
            store_obj = request_store(request)
            return run_audited_mutation(
                store_obj, identity, action="memory.superseded",
                operation=lambda: store_obj.supersede(identity.ctx, item_id, payload.item, payload.reason),
                target_id=lambda result: result.item_id or "collection",
                metadata=lambda result: {"status": result.status},
            )
        except (ValueError, KeyError, NotImplementedError, PermissionError) as exc:
            raise api_error(exc) from exc

    @app.get("/v1/memory/history", tags=["memory"])
    async def memory_history(
        request: Request,
        entity: str,
        attribute: str | None = None,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> list[dict[str, Any]]:
        try:
            store_obj = request_store(request)
            result = store_obj.history(identity.ctx, entity, attribute)
            # Quarantined content is hidden on every ordinary retrieval surface,
            # including history, because Node's frozen response contract omits status.
            visible = []
            for item in result:
                row = store_obj.conn.execute(
                    "SELECT status FROM nodes WHERE id = ? AND tenant = ?",
                    (item.id, identity.ctx.tenant_id),
                ).fetchone()
                if row is not None and row["status"] != "quarantined":
                    visible.append({**item.model_dump(mode="json"), "status": row["status"]})
            record_memory_read(
                store_obj, identity, action="memory.history_read",
                metadata={"result_count": len(visible)},
            )
            return visible
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc

    @app.get("/v1/memory/graph", tags=["memory"])
    async def memory_graph(
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> dict[str, Any]:
        store_obj = request_store(request)
        result = store_obj.graph(identity.ctx)
        record_memory_read(store_obj, identity, action="memory.retrieved",
                           metadata={"result_count": len(result["facts"])})
        return result

    @app.delete("/v1/memory/{item_id}", tags=["memory"])
    async def memory_delete(
        item_id: str,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:delete")),
    ) -> dict[str, Any]:
        try:
            store_obj = request_store(request)
            result = run_audited_mutation(
                store_obj, identity, action="memory.deleted",
                operation=lambda: store_obj.delete(identity.ctx, item_id),
                target_id=lambda value: item_id if value.deleted else "collection",
                metadata=lambda value: {"status": "deleted" if value.deleted else "not_deleted"},
            )
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc
        if not result.deleted:
            raise HTTPException(status_code=404, detail="Memory item not found or not active.")
        return result.model_dump(mode="json")

    @app.post("/v1/active/context", tags=["active-memory"])
    async def active_context(
        payload: ActiveContextRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> dict[str, Any]:
        """Read-only: bounded, conflict-aware context pack to place before the model call (untrusted data)."""
        try:
            store_obj = request_store(request)
            turn = begin_active_memory_turn(
                store_obj, identity.ctx, payload.query,
                profile_queries=payload.profile_queries, goal_queries=payload.goal_queries,
                entity=payload.entity, as_of=payload.as_of, k=payload.k,
                token_budget=payload.token_budget, expand=payload.expand, high_stakes=payload.high_stakes,
                include_contested=payload.include_contested,
            )
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc
        context = turn.context
        record_memory_read(
            store_obj, identity, action="memory.context_read",
            metadata={"result_count": len(context.items)},
        )
        return {
            "prompt_context": context.prompt_context,
            "estimated_tokens": context.estimated_tokens,
            "token_budget": context.token_budget,
            "notice": context.notice,
            "items": [item.model_dump(mode="json") for item in context.items],
            "sections": [{"name": sec.name, "query": sec.query, "item_ids": [i.id for i in sec.items]}
                         for sec in context.sections],
            "conflicts": [asdict(c) for c in context.conflicts],
        }

    @app.post("/v1/active/review", tags=["active-memory"])
    async def active_review(
        payload: ActiveReviewRequest,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> dict[str, Any]:
        """Pure policy check of proposed memory operations. Never writes and never authorizes a write."""
        review = review_active_memory_proposals(
            [MemoryProposal(**p.model_dump()) for p in payload.proposals],
            current_user_message=payload.current_user_message,
        )
        return {
            "decisions": [{"proposal": asdict(d.proposal), "eligible": d.eligible, "reason": d.reason}
                          for d in review.decisions],
            "note": ("Advisory only. Eligibility is not authorization: perform eligible mutations through the "
                     "scoped /v1/memory endpoints after the user confirms. A caller that skips this check is "
                     "not blocked by it."),
        }

    @app.post("/v1/handoff", tags=["handoff"])
    async def handoff_save(
        payload: HandoffSaveRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> dict[str, Any]:
        try:
            store_obj = request_store(request)
            value = run_audited_mutation(
                store_obj, identity, action="handoff.saved",
                operation=lambda: store_obj.handoff_save(identity.ctx, payload.session_id, payload.task_state),
                target_id=lambda result: result.id,
            )
            return value.model_dump(mode="json")
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/handoff/{packet_id}/resume", tags=["handoff"])
    async def handoff_resume(
        packet_id: str,
        payload: HandoffResumeRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> dict[str, Any]:
        try:
            store_obj = request_store(request)
            value = store_obj.handoff_resume(identity.ctx, packet_id, payload.target_model, payload.token_budget)
            record_memory_read(store_obj, identity, action="handoff.resumed", target_id=packet_id)
            return value.model_dump(mode="json")
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/handoff/{packet_id}/readback", tags=["handoff"])
    async def handoff_readback(
        packet_id: str,
        payload: HandoffReadbackRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> dict[str, Any]:
        try:
            store_obj = request_store(request)
            value = store_obj.handoff_readback(identity.ctx, packet_id, payload.readback)
            record_memory_read(
                store_obj, identity, action="handoff.readback", target_id=packet_id,
                metadata={"passed": value.passed},
            )
            return value.model_dump(mode="json")
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc

    @app.get("/v1/admin/audit", tags=["admin"])
    async def admin_audit(
        request: Request,
        limit: int = 50,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> list[dict[str, Any]]:
        try:
            return list_admin_audit(request_store(request).conn, identity.ctx, limit=limit)
        except ValueError as exc:
            raise api_error(exc) from exc

    @app.post("/v1/admin/revoke", tags=["admin"])
    async def memory_revoke_writer(
        payload: RevokeRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> dict[str, Any]:
        try:
            store_obj = request_store(request)
            value = run_audited_mutation(
                store_obj, identity, action="memory.writer_revoked",
                operation=lambda: store_obj.revoke_writer(identity.ctx, payload.writer_id, payload.since),
                target_id=lambda result: "writer",
                metadata=lambda result: {"removed_count": result.removed},
            )
            return value.model_dump(mode="json")
        except (ValueError, KeyError, NotImplementedError) as exc:
            raise api_error(exc) from exc


    def require_key_holder(request: Request) -> None:
        if request.state.session_id is not None:
            raise HTTPException(status_code=403, detail="Session tokens cannot manage sessions; use an API key.")

    @app.get("/v1/whoami", tags=["sessions"])
    async def whoami(request: Request, identity: KeyIdentity = Depends(current_identity)) -> dict[str, Any]:
        return {"tenant_id": identity.ctx.tenant_id, "project": identity.ctx.project,
                "writer_id": identity.ctx.writer_id, "trust_tier": identity.ctx.tier,
                "scopes": sorted(identity.scopes), "session_id": request.state.session_id}

    @app.post("/v1/sessions", tags=["sessions"])
    async def session_create(
        payload: SessionCreateRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> dict[str, Any]:
        require_key_holder(request)
        try:
            conn = request_store(request).conn
            scopes = check_token_request(identity, payload.scopes, payload.ttl_hours)
            session = create_session(conn, identity.ctx, payload.label)
            # The server's own interpreter: MCP hosts often cannot find "agm" on PATH.
            launch = mcp_launch()
            return {**session, **issue_token(conn, identity, session["id"], scopes, payload.ttl_hours), "mcp": launch}
        except (ValueError, KeyError, PermissionError) as exc:
            raise api_error(exc) from exc

    @app.get("/v1/sessions", tags=["sessions"])
    async def session_list(
        request: Request,
        limit: int = 50,
        identity: KeyIdentity = Depends(require_scope("memory:read")),
    ) -> list[dict[str, Any]]:
        require_key_holder(request)
        try:
            return list_sessions(request_store(request).conn, identity.ctx, limit=limit)
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/sessions/{session_id}/close", tags=["sessions"])
    async def session_close(
        session_id: str,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("memory:write")),
    ) -> dict[str, bool]:
        require_key_holder(request)
        try:
            return {"closed": close_session(request_store(request).conn, identity.ctx, session_id)}
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/connections", tags=["connections"])
    async def connection_create(
        payload: ConnectionCreateRequest,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> dict[str, Any]:
        try:
            return create_connection(
                request_store(request).conn, identity.ctx,
                name=payload.name, endpoint=payload.endpoint, scopes=payload.scopes,
            )
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    @app.get("/v1/connections", tags=["connections"])
    async def connection_list(
        request: Request,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> list[dict[str, Any]]:
        try:
            return list_connections(request_store(request).conn, identity.ctx)
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    @app.post("/v1/connections/{connection_id}/test", tags=["connections"])
    async def connection_test(
        connection_id: str,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> dict[str, Any]:
        try:
            conn = request_store(request).conn
            # Probe in a thread: probing this same server on the event loop would deadlock.
            endpoint = connection_endpoint(conn, identity.ctx, connection_id)
            outcome = await asyncio.to_thread(probe_endpoint, endpoint)
            return test_connection(conn, identity.ctx, connection_id, outcome=outcome)
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    @app.delete("/v1/connections/{connection_id}", tags=["connections"])
    async def connection_delete(
        connection_id: str,
        request: Request,
        identity: KeyIdentity = Depends(require_scope("admin")),
    ) -> dict[str, bool]:
        try:
            return {"deleted": delete_connection(request_store(request).conn, identity.ctx, connection_id)}
        except (ValueError, KeyError) as exc:
            raise api_error(exc) from exc

    if setup_owner_key:
        register_setup_routes(app, setup_owner_key)

    if ui_dir is not None and (Path(ui_dir) / "index.html").is_file():
        from fastapi.staticfiles import StaticFiles
        # Mounted last so API routes always win; same origin, so no CORS is needed.
        app.mount("/", StaticFiles(directory=str(ui_dir), html=True), name="dashboard")

    return app


# Importing the module is safe; the store is opened only inside FastAPI lifespan.
app = create_app()
