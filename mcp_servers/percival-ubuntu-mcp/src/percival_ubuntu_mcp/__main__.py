"""Module entrypoint for `python -m percival_ubuntu_mcp`."""

from __future__ import annotations

import asyncio
import logging
import sys

from .server import main


def run() -> None:
    """Run the MCP server CLI."""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSecure Ubuntu MCP Server stopped by user.", file=sys.stderr)
    except Exception as exc:
        logging.getLogger(__name__).critical(
            "Server exited with a critical error: %s", exc, exc_info=True
        )
        sys.exit(1)


if __name__ == "__main__":
    run()
