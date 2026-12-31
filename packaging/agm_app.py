"""Entry point of the packaged application."""
import sys

from agm import desktop

if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "open"
    if command == "serve-mcp":
        from agm.mcp_server import main

        desktop.ensure_server()
        main()
    else:
        try:
            raise SystemExit(desktop.serve(open_browser=command != "background"))
        except OSError as exc:
            input(f"AGM could not start: {exc}\nPress Enter to close.")
            raise SystemExit(1) from exc
