import pytest

from agm.mcp_config import MCPConfig


def test_mcp_config_defaults_to_existing_stdio_transport():
    config = MCPConfig()
    assert config.transport == "stdio"
    assert config.host == "127.0.0.1"
    assert config.port == 8766
    assert config.oauth_issuer is None


@pytest.mark.parametrize("host", ["0.0.0.0", "192.0.2.10", "agm.example.com", None])
def test_mcp_config_rejects_non_loopback_binding(host):
    with pytest.raises(ValueError, match="Non-loopback"):
        MCPConfig(host=host)


@pytest.mark.parametrize("port", [0, -1, 65536, True, "8766"])
def test_mcp_config_rejects_invalid_port(port):
    with pytest.raises(ValueError, match="AGM_MCP_PORT"):
        MCPConfig(port=port)  # type: ignore[arg-type]


@pytest.mark.parametrize("issuer", [None, "http://issuer.example", "https://user:pass@issuer.example", "https://issuer.example?x=1"])
def test_streamable_http_requires_clean_https_oauth_issuer(issuer):
    with pytest.raises(ValueError, match="HTTPS OAuth 2.1"):
        MCPConfig(transport="streamable-http", oauth_issuer=issuer)


def test_streamable_http_config_accepts_https_issuer_but_does_not_start_transport():
    config = MCPConfig(transport="streamable-http", oauth_issuer="https://issuer.example/tenant")
    assert config.transport == "streamable-http"
    assert config.oauth_issuer == "https://issuer.example/tenant"


def test_mcp_config_from_env_defaults_to_stdio(monkeypatch):
    monkeypatch.delenv("AGM_MCP_TRANSPORT", raising=False)
    monkeypatch.delenv("AGM_MCP_HOST", raising=False)
    monkeypatch.delenv("AGM_MCP_PORT", raising=False)
    monkeypatch.delenv("AGM_MCP_OAUTH_ISSUER", raising=False)
    assert MCPConfig.from_env().transport == "stdio"


def test_mcp_config_rejects_unknown_transport():
    with pytest.raises(ValueError, match="AGM_MCP_TRANSPORT"):
        MCPConfig(transport="http")  # type: ignore[arg-type]


def test_mcp_config_rejects_empty_oauth_audience():
    with pytest.raises(ValueError, match="audience"):
        MCPConfig(oauth_audience=" ")


def test_mcp_config_from_env_rejects_non_integer_port(monkeypatch):
    monkeypatch.setenv("AGM_MCP_PORT", "not-a-port")
    with pytest.raises(ValueError, match="AGM_MCP_PORT"):
        MCPConfig.from_env()
