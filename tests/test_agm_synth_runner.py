from __future__ import annotations

import importlib.util
from pathlib import Path

SYNTH_DIR = Path(__file__).parents[1] / "tools" / "agm-synth"
SPEC = importlib.util.spec_from_file_location("agm_synth_run", SYNTH_DIR / "run.py")
assert SPEC and SPEC.loader


def test_synthetic_runner_security_scenarios(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(SYNTH_DIR))
    runner = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(runner)
    server, thread, clients = runner.start_server(tmp_path)
    try:
        results = runner.scenarios(clients, tmp_path / "synth.db")
    finally:
        server.should_exit = True
        thread.join(timeout=10)

    assert not thread.is_alive(), "synthetic AGM API server did not shut down"
    failed = {name: value for name, value in results.items() if value != "PASS"}
    assert results and not failed, f"synthetic security scenarios failed: {failed}"
