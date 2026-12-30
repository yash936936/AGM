# Local API key lifecycle proposal

Status: **proposal only**. No key format, authentication behavior, CLI command, REST route or migration has been changed. This proposal concerns the existing local loopback REST API key file only. It does not select an OAuth 2.1 issuer or authorize remote MCP credentials; D-073 remains binding.

## Current implementation

- API keys authenticate through the existing `X-API-Key` header.
- The registry accepts hashed `api_key_hash` records and legacy plaintext `api_key` records. Hashes use SHA-256 because generated keys have high entropy.
- `ReloadingKeyRegistry` reloads the key file when it changes. A missing file yields an empty registry; a malformed replacement retains the last known-good registry.
- `add_agent_key` stores only a hash, writes atomically, fsyncs and attempts mode `0600`.
- Records have tenant, writer, project, tier and scopes, but no stable key ID, issue time, expiry or revocation timestamp.
- Removing a key from a valid file revokes it after reload. There is no explicit rotate/revoke lifecycle or expiry enforcement.

## Proposed record format

New records should contain:

- `key_id`: stable opaque identifier, generated independently from the secret.
- `api_key_hash`: SHA-256 hash of the high-entropy secret; never the plaintext key.
- `created_at`, `expires_at`: timezone-aware UTC RFC 3339 timestamps.
- `revoked_at`: nullable UTC timestamp; a non-null value denies authentication.
- Existing identity fields: `tenant_id`, `writer_id`, `project`, `trust_tier`, `scopes`, and optional `agent`.

Authentication should reject a key when it is revoked, expired, has an invalid expiry timestamp, or is otherwise malformed. Expiry is exclusive: a key is invalid at and after `expires_at`. New records must have an expiry. Do not silently treat missing expiry as unlimited for newly issued keys.

## Issue, rotate and revoke

- Issue: generate a high-entropy `agm_` secret, display it once, store only its hash, and atomically replace the local key file.
- Rotate: issue a new key with the same least-privilege identity/scopes, then revoke the old key. A short, explicitly bounded overlap may be allowed to avoid agent downtime.
- Revoke: set `revoked_at` and reload the registry. Do not log the secret or hash.
- List: show key ID, owner/tenant/project, scopes, issue/expiry/revocation timestamps and status only. Never display hashes or plaintext.
- Audit: append `credential.issued`, `credential.rotated` and `credential.revoked` metadata. Include key ID, actor, tenant/project, scopes and timestamps only. Do not include key material.

A local CLI is preferred over adding credential-management REST routes. File writes should retain the current atomic replace, fsync and restrictive permissions.

## Migration choices requiring owner approval

| Decision | Options | Suggested default |
|---|---|---|
| New-key lifetime | 30 / 90 / 180 days | 90 days |
| Existing keys without expiry | immediate re-issue / 30-day grace / 90-day grace | 30-day grace, then fail closed |
| Rotation overlap | none / 24 hours / 72 hours | 24 hours |
| Malformed key file on reload | keep last-known-good / fail closed | fail closed after an invalid security-sensitive update; atomic writes reduce partial-file risk |
| Management surface | local CLI / admin REST routes | local CLI only |
| Audit retention | operator-defined retention window | owner/reviewer must specify before G2 |

Do not infer legacy key creation dates. A migration must either explicitly re-issue legacy keys or use an owner-approved grace deadline; it must not assign invented `created_at` values and then pretend those dates are historical facts.

## Required tests before implementation is accepted

- Expired, revoked and malformed-expiry keys return 401.
- A key valid immediately before its expiry is denied at the expiry boundary.
- New issue stores only a hash and returns the secret once.
- Rotation overlap and old-key revocation follow the approved deadline.
- Registry reload observes issue/revoke changes without server restart.
- Invalid-file behavior matches the approved fail-open/fail-closed policy.
- File replacement remains atomic and mode `0600` where supported.
- Audit rows contain only approved metadata and never key material.
- Existing tenant/project/scope authorization behavior remains unchanged.

## Security boundary

This proposal does not change the remote MCP decision. D-073 still requires OAuth 2.1 for a future Streamable HTTP transport, does not approve static bearer/API-key fallback, and keeps non-loopback exposure blocked until G2 and separate production approval. The current service remains loopback-only.
