"""Command-line interface. Only this module writes human-readable output to stdout."""
from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path

from .config import ReloadingKeyRegistry, ensure_loopback_host
from .bootstrap import bootstrap_owner
from .models import Ctx, Readback, TaskState, WriteItem
from .store import MemoryStore
from .trust import DEFAULT_ARCHIVE_THRESHOLD, lifecycle_candidates


def _demo() -> int:
    with tempfile.TemporaryDirectory(prefix="agm-demo-") as tmp:
        db_path = str(Path(tmp) / "demo.db")
        ctx = Ctx(tenant_id="demo", writer_id="demo-cli", tier="human_verified")
        with MemoryStore(db_path) as store:
            first = store.write(ctx, WriteItem(
                kind="fact", entity="AGM", attribute="phase", value="draft",
                text="AGM is in draft phase", valid_from="2026-01-01T00:00:00Z",
            ))
            corrected = store.write(ctx, WriteItem(
                kind="fact", entity="AGM", attribute="phase", value="Phase 5",
                text="AGM is in Phase 5", valid_from="2026-03-01T00:00:00Z",
            ))
            store.write(ctx, WriteItem(
                kind="episode", text="The design uses an append-only event log.",
            ))
            print("Current memories:")
            for item in store.retrieve(ctx, "AGM phase", entity="AGM", k=8).items:
                print(f"  {item.entity}.{item.attribute} = {item.value} [{item.id}]")
            print("Including superseded memories:")
            for item in store.retrieve(ctx, "AGM phase", entity="AGM", k=8, include_superseded=True).items:
                print(f"  {item.value} [{item.id}]")
            deleted = store.delete(ctx, str(first.item_id))
            print(f"Delete old draft: {deleted.deleted}; replacement: {corrected.item_id}")
            task = TaskState(
                goal="Continue the AGM prototype safely",
                plan=["Compare flat and graph retrieval", "Review lifecycle candidates"],
                decisions=[{"text": "Keep SQLite as the event store", "rationale": "Single-file local prototype"}],
                open_questions=["Review synthetic evaluation limitations"],
            )
            packet = store.handoff_save(ctx, "phase5-demo", task)
            resumed = store.handoff_resume(ctx, packet.id, "demo-target-model", token_budget=160)
            readback = store.handoff_readback(ctx, packet.id, Readback(
                goal="Continue the AGM prototype safely",
                decisions=["Keep SQLite as the event store"],
                open_items=["Review synthetic evaluation limitations"],
            ))
            print(f"Handoff saved: {packet.id}; estimated context tokens: {resumed.estimated_tokens}")
            print(f"Handoff readback passed: {readback.passed}")
    return 0


def _lifecycle(args: argparse.Namespace) -> int:
    if not args.dry_run:
        raise SystemExit("Phase 5 only supports `agm lifecycle --dry-run`; no archival writes are implemented.")
    try:
        candidates_threshold = float(args.threshold)
    except (TypeError, ValueError) as exc:
        raise SystemExit("--threshold must be a number between 0 and 1") from exc
    if not 0.0 <= candidates_threshold <= 1.0:
        raise SystemExit("--threshold must be between 0 and 1")
    with MemoryStore(args.db) as store:
        candidates = lifecycle_candidates(
            store.conn, threshold=candidates_threshold,
            tenant=args.tenant, project=args.project,
        )
        print(f"Lifecycle dry run: {len(candidates)} candidate(s); threshold={candidates_threshold:.2f}")
        print("No events or memory views were changed.")
        for item in candidates:
            entity = f" entity={item['entity']}" if item["entity"] else ""
            print(
                f"  {item['id']} kind={item['kind']}{entity} "
                f"idle_days={item['idle_days']} decay_weight={item['decay_weight']:.4f} "
                f"usage_count={item['usage_count']}"
            )
    return 0


def _bootstrap_owner(args: argparse.Namespace) -> int:
    try:
        key = bootstrap_owner(args.keys, tenant_id=args.tenant, writer_id=args.writer, project=args.project)
    except FileExistsError:
        raise SystemExit(f"Refusing to overwrite existing key file: {args.keys}")
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Owner key file created at {args.keys} (it stores only a hash of the key).")
    print("Owner API key, shown ONCE; copy it now and keep it secret:")
    print(f"  {key}")
    print("The API remains loopback-only by default.")
    return 0


def _default_ui() -> str | None:
    for candidate in (Path("ui/dist"), Path(__file__).resolve().parents[2] / "ui" / "dist"):
        if (candidate / "index.html").is_file():
            return str(candidate)
    return None


def _start(args: argparse.Namespace) -> int:
    keys = args.keys or os.environ.get("AGM_KEYS_FILE", "agm.keys.json")
    if not Path(keys).expanduser().exists():
        key = bootstrap_owner(keys, tenant_id="local", writer_id="owner", project="default")
        print(f"First run: created {keys}. Your owner key, shown ONCE (paste it into the dashboard):")
        print(f"  {key}")
    args.keys = keys
    ui = _default_ui()
    url = f"http://127.0.0.1:{args.port}"
    print(f"Dashboard: {url}" if ui else "Dashboard not built. Run: cd ui && npm install && npm run build")
    print(f'New MCP session: AGM_API_KEY=<owner key> agm session new "my-agent" --base-url {url}')
    return _serve_api(args)


def _serve_api(args: argparse.Namespace) -> int:
    ensure_loopback_host(args.host)
    try:
        import uvicorn
    except ImportError as exc:
        raise SystemExit("REST API dependencies are missing. Run `python -m pip install -e '.[dev]'`.") from exc
    from .api import create_app
    try:
        registry = ReloadingKeyRegistry(args.keys)
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    if not registry.identities:
        raise SystemExit(
            "No API keys are configured. Copy examples/agm.keys.example.json to agm.keys.json, "
            "replace the sample values with long random keys, and retry."
        )
    try:
        rate_limit_requests = int(os.environ.get("AGM_API_RATE_LIMIT_REQUESTS", "600"))
    except ValueError as exc:
        raise SystemExit("AGM_API_RATE_LIMIT_REQUESTS must be a positive integer.") from exc
    uvicorn.run(
        create_app(db_path=args.db, key_registry=registry, rate_limit_requests=rate_limit_requests,
                   ui_dir=_default_ui()),
        host=args.host,
        port=args.port,
        log_level="info",
    )
    return 0


def _doctor(args: argparse.Namespace) -> int:
    from .diagnostics import run_doctor

    ctx = Ctx(
        tenant_id=args.tenant,
        writer_id=args.writer,
        tier="trusted_agent",
        project=args.project,
    )
    queries = None
    if args.query:
        queries = [
            {
                "id": f"custom-{index + 1}",
                "family": "custom",
                "query": query,
                "entity": args.entity,
                "as_of": args.as_of,
                "gold": [],
            }
            for index, query in enumerate(args.query)
        ]
    with MemoryStore(args.db) as store:
        report = run_doctor(
            store,
            ctx,
            queries=queries,
            modes=args.mode,
            k=args.k,
            log_path=args.log,
            include_content=args.include_content,
            tail_events=args.tail_events,
        )
    print(f"Memory Doctor: {report['status']} (structural audit: {report['audit_status']})")
    print(f"Scope: tenant={args.tenant}, project={args.project}")
    print(f"Retrieval probes: {report['probe_count']}")
    for row in report["queries"]:
        accuracy = "n/a" if row["correctness"] is None else f"{100 * row['correctness']:.1f}%"
        print(
            f"  {row['mode']:5s} {row['family']:16s} {row['probe_id']}: "
            f"correctness={accuracy}, results={row['result_count']}, "
            f"abstain={row['harness_abstain']}, latency={row['elapsed_ms']:.2f} ms, "
            f"SQL={row['sql_statement_count']}"
        )
        for diagnosis in row["diagnosis"]:
            print(f"    DIAGNOSIS: {diagnosis}")
    for finding in report["findings"]:
        print(f"[{finding['severity']}] {finding['code']}: {finding['message']}")
    print(f"Full JSONL trace: {args.log}")
    has_errors = any(row["severity"] == "ERROR" for row in report["findings"])
    return 1 if has_errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agm", description="Adaptive Graph Memory")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("demo", help="run a temporary write/retrieve/correction/delete demo")

    rebuild = subparsers.add_parser("rebuild", help="rebuild all views from the event log")
    rebuild.add_argument("--db", required=True, metavar="PATH")

    owner = subparsers.add_parser("bootstrap-owner", help="create a local owner API-key file")
    owner.add_argument("--keys", default="agm.keys.json", metavar="PATH", help="new key file; must not already exist")
    owner.add_argument("--tenant", required=True, help="owner tenant identifier")
    owner.add_argument("--writer", default="owner", help="owner writer identifier")
    owner.add_argument("--project", default="default", help="owner project")

    api = subparsers.add_parser("serve-api", help="run the authenticated local REST API")
    api.add_argument("--db", default=None, metavar="PATH", help="SQLite path (default: AGM_DB_PATH or ./agm.db)")
    api.add_argument("--keys", default=None, metavar="PATH", help="JSON API-key file (default: AGM_KEYS_FILE or ./agm.keys.json)")
    api.add_argument("--host", default="127.0.0.1", help="loopback bind address; remote binds are disabled")
    api.add_argument("--port", type=int, default=8765)

    start = subparsers.add_parser("start", help="first-run setup, then serve the API and dashboard")
    start.add_argument("--db", default=None, metavar="PATH")
    start.add_argument("--keys", default=None, metavar="PATH")
    start.add_argument("--port", type=int, default=8765)
    start.set_defaults(host="127.0.0.1")

    desk = subparsers.add_parser("app", help="run as the desktop app (automatic setup and sign-in)")
    desk.add_argument("--no-browser", action="store_true")

    subparsers.add_parser("serve-mcp", help="run the MCP stdio wrapper over a running AGM API (needs the mcp extra)")

    from .cli_client import add_client_commands
    add_client_commands(subparsers)

    hk = subparsers.add_parser("hash-keys", help="replace plaintext keys in a key file with hashes (irreversible)")
    hk.add_argument("--keys", default="agm.keys.json", metavar="PATH")

    lifecycle = subparsers.add_parser("lifecycle", help="inspect memories that would be archived (read-only)")
    lifecycle.add_argument("--db", required=True, metavar="PATH")
    lifecycle.add_argument("--dry-run", action="store_true", required=True,
                          help="required; Phase 5 does not perform archival writes")
    lifecycle.add_argument("--threshold", type=float, default=DEFAULT_ARCHIVE_THRESHOLD,
                          help=f"archive-candidate decay threshold, 0..1 (default: {DEFAULT_ARCHIVE_THRESHOLD})")
    lifecycle.add_argument("--tenant", default=None, help="optional tenant filter")
    lifecycle.add_argument("--project", default=None, help="optional project filter")

    doctor = subparsers.add_parser("doctor", help="audit memory consistency and trace flat/graph retrieval")
    doctor.add_argument("--db", required=True, metavar="PATH", help="SQLite path to inspect")
    doctor.add_argument("--tenant", required=True, help="tenant scope to inspect")
    doctor.add_argument("--project", default="default", help="project scope (default: default)")
    doctor.add_argument("--writer", default="memory-doctor", help="diagnostic identity")
    doctor.add_argument("--query", action="append", help="custom query; repeat to trace multiple queries")
    doctor.add_argument("--entity", default=None, help="optional entity scope for all custom queries")
    doctor.add_argument("--as-of", default=None, help="optional ISO timestamp for temporal custom queries")
    doctor.add_argument("--mode", choices=("flat", "graph"), action="append", help="retrieval mode; default runs both")
    doctor.add_argument("--k", type=int, default=8, help="max retrieved items (default: 8)")
    doctor.add_argument("--log", default="logs/memory-doctor.jsonl", help="append-only JSONL trace path")
    doctor.add_argument("--include-content", action="store_true", help="include secret-redacted query/content snippets in local logs")
    doctor.add_argument("--tail-events", type=int, default=20, help="number of recent tenant events to include (0 disables; default: 20)")

    args = parser.parse_args(argv)
    if args.command == "demo":
        return _demo()
    if args.command == "rebuild":
        with MemoryStore(args.db) as store:
            store.rebuild_views()
            count = int(store.conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
            print(f"Rebuilt views: {count} nodes")
        return 0
    if args.command == "lifecycle":
        return _lifecycle(args)
    if args.command == "bootstrap-owner":
        return _bootstrap_owner(args)
    if args.command == "start":
        return _start(args)
    if args.command == "app":
        from .desktop import serve
        return serve(open_browser=not args.no_browser)
    if args.command == "serve-api":
        return _serve_api(args)
    if args.command == "serve-mcp":
        try:
            from .mcp_server import main as serve_mcp
        except ImportError as exc:
            raise SystemExit('MCP support is not installed. Run: pip install -e ".[mcp]"') from exc
        from .client import AgmError
        try:
            serve_mcp()
        except AgmError as exc:
            raise SystemExit(str(exc)) from exc
        return 0
    if args.command == "doctor":
        return _doctor(args)
    if args.command == "hash-keys":
        from .agent_keys import hash_key_file
        try:
            count = hash_key_file(args.keys)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        print(f"Converted {count} plaintext key(s) in {args.keys} to hashes. The plaintext keys are not recoverable from the file.")
        return 0
    if args.command in {"mem", "handoff", "connect", "active", "session"}:
        from .cli_client import run_client_command
        try:
            code, text = run_client_command(args)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        print(text)
        return code
    return 2
