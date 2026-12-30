"""Transport-neutral configuration for the optional AGM MCP adapter.

STDIO remains the only implemented transport. Streamable HTTP settings are
validated here for design/configuration parity but cannot start a listener.
Non-loopback binding is rejected unconditionally until a separately reviewed
G2-approved implementation replaces this guard.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlparse

from .config import ensure_loopback_host

MCPTransport = Literal["stdio", "streamable-http"]


@dataclass(frozen=True)
class MCPConfig:
    transport: MCPTransport = "stdio"
    host: str = "127.0.0.1"
    port: int = 8766
    oauth_issuer: str | None = None
    oauth_audience: str = "agm-mcp"

    def __post_init__(self) -> None:
        if self.transport not in {"stdio", "streamable-http"}:
            raise ValueError("AGM_MCP_TRANSPORT must be 'stdio' or 'streamable-http'.")
        if not isinstance(self.port, int) or isinstance(self.port, bool) or not 1 <= self.port <= 65535:
            raise ValueError("AGM_MCP_PORT must be an integer from 1 to 65535.")
        if not isinstance(self.host, str) or not self.host.strip():
            raise ValueError("MCP host must be a non-empty loopback address.")
        try:
            ensure_loopback_host(self.host)
        except RuntimeError as exc:
            raise ValueError("Non-loopback MCP binding is disabled until G2 security approval.") from exc
        if not isinstance(self.oauth_audience, str) or not self.oauth_audience.strip():
            raise ValueError("MCP OAuth audience must not be empty.")
        if self.transport == "streamable-http":
            if not isinstance(self.oauth_issuer, str):
                raise ValueError("Streamable HTTP requires an HTTPS OAuth 2.1 issuer URL without user-info, query or fragment.")
            parsed = urlparse(self.oauth_issuer)
            if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
                raise ValueError("Streamable HTTP requires an HTTPS OAuth 2.1 issuer URL without user-info, query or fragment.")

    @classmethod
    def from_env(cls) -> "MCPConfig":
        raw_port = os.environ.get("AGM_MCP_PORT", "8766")
        try:
            port = int(raw_port)
        except ValueError as exc:
            raise ValueError("AGM_MCP_PORT must be an integer from 1 to 65535.") from exc
        transport = os.environ.get("AGM_MCP_TRANSPORT", "stdio").strip().lower()
        return cls(
            transport=transport,  # type: ignore[arg-type]
            host=os.environ.get("AGM_MCP_HOST", "127.0.0.1"),
            port=port,
            oauth_issuer=os.environ.get("AGM_MCP_OAUTH_ISSUER") or None,
            oauth_audience=os.environ.get("AGM_MCP_OAUTH_AUDIENCE", "agm-mcp"),
        )
