import asyncio
import json
import os
import socket
import subprocess
import sys
import time

import pytest

pytest.importorskip("mcp")

from mcp import Client  # noqa: E402

from agm.client import AgmClient, AgmError  # noqa: E402
from agm.mcp_server import build_server  # noqa: E402


@pytest.fixture()
def api(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    out = subprocess.run([sys.executable, "-m", "agm", "bootstrap-owner", "--tenant", "t"],
                         cwd=tmp_path, capture_output=True, text=True, check=True).stdout
    key = next(w.strip("\"'") for w in out.replace("=", " ").split() if w.strip("\"'").startswith("agm_"))
    proc = subprocess.Popen([sys.executable, "-m", "agm", "serve-api", "--port", str(port), "--db", "a.db"],
                            cwd=tmp_path, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    client = AgmClient(f"http://127.0.0.1:{port}", key)
    for _ in range(100):
        try:
            client.health()
            break
        except AgmError:
            time.sleep(0.1)
    yield client
    proc.terminate()
    proc.wait(timeout=10)


def _call(client, name, args):
    async def run():
        async with Client(build_server(client)) as mcp:
            result = await mcp.call_tool(name, args)
            return result.is_error, result.content[0].text
    return asyncio.run(run())


def test_exposes_no_destructive_tools(api):
    async def run():
        async with Client(build_server(api)) as mcp:
            return {t.name for t in (await mcp.list_tools()).tools}
    assert asyncio.run(run()) == {
        "memory_recall", "memory_remember", "memory_history", "memory_status",
        "handoff_save", "handoff_resume"}


def test_remember_correct_recall_history(api):
    fact = {"entity": "deploy", "attribute": "deadline"}
    assert "added" in _call(api, "memory_remember", {**fact, "value": "Friday", "text": "Deploy deadline is Friday"})[1]
    assert "superseded" in _call(api, "memory_remember", {**fact, "value": "Monday", "text": "Deploy deadline is Monday"})[1]
    recalled = _call(api, "memory_recall", {"query": "deploy deadline"})[1]
    assert "Monday" in recalled and "Friday" not in recalled
    history = _call(api, "memory_history", {"entity": "deploy"})[1]
    assert "Friday" in history and "[past]" in history


def test_incomplete_fact_is_an_error(api):
    is_error, text = _call(api, "memory_remember", {"text": "x"})
    assert is_error and "entity" in text


def test_handoff_round_trip(api):
    saved = _call(api, "handoff_save", {"session_id": "s1", "goal": "ship the release",
                                      "plan": ["tag"], "progress": ["built"], "open_questions": ["when?"]})[1]
    packet = saved.split()[-1]
    assert "ship the release" in _call(api, "handoff_resume", {"packet_id": packet, "target_model": "m"})[1]


def test_server_errors_are_readable(api):
    bad = AgmClient(api.base_url, "agm_not_a_real_key")
    is_error, text = _call(bad, "memory_recall", {"query": "x"})
    assert is_error and "API key" in text


def test_stdio_server_starts_from_cli(api):
    from mcp import StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def run():
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "agm", "serve-mcp"],
            env={**os.environ, "AGM_API_KEY": api._api_key, "AGM_BASE_URL": api.base_url})
        async with Client(stdio_client(params)) as mcp:
            return len((await mcp.list_tools()).tools)
    assert asyncio.run(run()) == 6


def test_status_and_printed_config(api):
    assert "reachable" in _call(api, "memory_status", {})[1]
    out = subprocess.run(
        [sys.executable, "-m", "agm", "mcp-config", "--base-url", api.base_url],
        env={**os.environ, "AGM_API_KEY": api._api_key}, capture_output=True, text=True, check=True).stdout
    server = json.loads(out)["mcpServers"]["agm"]
    assert server["command"] == sys.executable and server["args"][-1] == "serve-mcp"
