"""Main server implementation for IMAP MCP."""

import argparse
import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncIterator, Dict

from mcp.server.fastmcp import FastMCP

from percival_imap_mcp.config import load_config
from percival_imap_mcp.imap_client import ImapClient
from percival_imap_mcp.tools import register_tools

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("percival_imap_mcp")

@asynccontextmanager
async def server_lifespan(server: FastMCP) -> AsyncIterator[Dict]:
    """Server lifespan manager to handle IMAP client lifecycle.
    
    Args:
        server: MCP server instance
        
    Yields:
        Context dictionary containing IMAP client
    """
    config = load_config()
    imap_client = ImapClient(
        config.imap, 
        allowed_folders=config.allowed_folders,
        protected_senders=config.protected_senders,
        trash_folder=config.trash_folder
    )
    
    try:
        logger.info("Connecting to IMAP server...")
        imap_client.connect()
        yield {"imap_client": imap_client}
    finally:
        logger.info("Disconnecting from IMAP server...")
        imap_client.disconnect()


def create_server(debug: bool = False) -> FastMCP:
    """Create and configure the MCP server.

    Args:
        debug: Enable debug mode

    Returns:
        Configured MCP server instance
    """
    if debug:
        logger.setLevel(logging.DEBUG)
        
    server = FastMCP(
        "percival-imap",
        lifespan=server_lifespan,
    )
    
    register_tools(server)
    return server


def main() -> None:
    """Run the IMAP MCP server."""
    parser = argparse.ArgumentParser(description="Percival IMAP MCP Server")
    parser.add_argument("--dev", action="store_true", help="Enable development mode")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--version", action="store_true", help="Show version information and exit")
    args = parser.parse_args()
    
    if args.version:
        print("Percival IMAP MCP Server version 0.2.0")
        return
    
    server = create_server(args.debug)
    logger.info("Starting server{}...".format(" in development mode" if args.dev else ""))
    server.run()
    
if __name__ == "__main__":
    main()
