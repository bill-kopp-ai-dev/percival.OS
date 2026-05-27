#!/usr/bin/env python3
import argparse
import asyncio
import json
import logging
import os
import sys
from typing import Sequence

def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Percival OpenCV MCP Server")
    parser.add_argument("--mode", choices=("stdio", "sse", "streamable-http"), default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--log-level", default="INFO")
    parser.add_argument("--print-profile", action="store_true")

    args = parser.parse_args(argv)

    # Basic logging setup to stderr before everything else
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stderr)]
    )
    logger = logging.getLogger("percival-opencv-mcp")

    # Import profile utilities
    from utils.nanobot_profile import SERVER_NAME, build_nanobot_profile
    
    if args.print_profile:
        print(json.dumps(build_nanobot_profile(), indent=2))
        return

    logger.info(f"Starting {SERVER_NAME} in {args.mode} mode...")

    # Deferred imports of tools to avoid side-effects during startup configuration
    try:
        from server import mcp
        import tools.computer_vision
        import tools.image_basics
        import tools.image_processing
        import tools.video_processing
        import tools.security
        logger.debug("Tools registered successfully.")
    except Exception as e:
        logger.error(f"Failed to load tools: {e}", exc_info=True)
        sys.exit(1)

    try:
        if args.mode == "stdio":
            # Ensure stdout is unbuffered for MCP protocol
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, write_through=True)
            mcp.run(transport="stdio")
        else:
            mcp.run(transport=args.mode, host=args.host, port=args.port)
    except Exception as e:
        logger.error(f"Server runtime error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("Server shut down.")

if __name__ == "__main__":
    main()
