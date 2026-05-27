"""Tests for the server module."""

import pytest
from unittest import mock
import argparse
from contextlib import AsyncExitStack
import logging

from mcp.server.fastmcp import FastMCP

from percival_imap_mcp.server import create_server, server_lifespan, main
from percival_imap_mcp.config import ServerConfig, ImapConfig


class TestServer:
    """Tests for the server module."""

    def test_create_server(self):
        """Test server creation with default configuration."""
        server = create_server()
        assert isinstance(server, FastMCP)

    def test_create_server_with_debug(self):
        """Test server creation with debug mode enabled."""
        with mock.patch("percival_imap_mcp.server.logger") as mock_logger:
            create_server(debug=True)
            mock_logger.setLevel.assert_called_with(logging.DEBUG)

    @pytest.mark.asyncio
    async def test_server_lifespan(self):
        """Test server lifespan context manager."""
        mock_server = mock.MagicMock()
        mock_config = ServerConfig(
            imap=ImapConfig(
                host="imap.example.com",
                port=993,
                username="test@example.com",
                password="password",
                use_ssl=True
            ),
            allowed_folders=["INBOX", "Sent"],
            protected_senders=["boss@company.com"],
            trash_folder="Trash"
        )
        
        with mock.patch("percival_imap_mcp.server.load_config", return_value=mock_config):
            with mock.patch("percival_imap_mcp.server.ImapClient") as MockImapClient:
                mock_client = MockImapClient.return_value
                
                async with AsyncExitStack() as stack:
                    context = await stack.enter_async_context(server_lifespan(mock_server))
                    
                    # Verify ImapClient was created with security params
                    MockImapClient.assert_called_once_with(
                        mock_config.imap,
                        allowed_folders=mock_config.allowed_folders,
                        protected_senders=mock_config.protected_senders,
                        trash_folder=mock_config.trash_folder
                    )
                    
                    mock_client.connect.assert_called_once()
                    assert context["imap_client"] == mock_client
                
                mock_client.disconnect.assert_called_once()

    def test_main_version(self):
        """Test the --version flag."""
        with mock.patch("sys.argv", ["server.py", "--version"]):
            # Should print version and return without error
            main()

    def test_main_env_config(self, monkeypatch):
        """Test main function runs without error."""
        with mock.patch("sys.argv", ["server.py"]):
            with mock.patch("percival_imap_mcp.server.create_server") as mock_create:
                with mock.patch("percival_imap_mcp.server.argparse.ArgumentParser.parse_args") as mock_parse:
                    mock_args = argparse.Namespace(debug=False, dev=False, version=False)
                    mock_parse.return_value = mock_args
                    
                    mock_server = mock.MagicMock()
                    mock_create.return_value = mock_server
                    
                    main()
                    
                    mock_create.assert_called_once_with(False)
                    mock_server.run.assert_called_once()
