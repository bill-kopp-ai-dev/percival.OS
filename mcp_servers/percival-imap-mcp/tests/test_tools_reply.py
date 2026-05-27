"""Tests for reply-related MCP tools."""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime
from typing import Dict, List, Optional

from mcp.server.fastmcp import FastMCP, Context

from percival_imap_mcp.models import Email, EmailAddress, EmailContent
from percival_imap_mcp.tools import register_tools


class TestToolsReply:
    """Test class for reply-related MCP tools."""

    @pytest.fixture
    def mock_email(self):
        """Create a mock email object for testing."""
        email = Email(
            message_id="<test123@example.com>",
            subject="Test Email",
            from_=EmailAddress(name="Sender", address="sender@example.com"),
            to=[EmailAddress(name="Recipient", address="recipient@example.com")],
            cc=[],
            date=datetime.now(),
            content=EmailContent(text="Test content", html="<p>Test content</p>"),
            attachments=[],
            flags=["\\Seen"],
            headers={},
            folder="INBOX",
            uid=1
        )
        return email

    @pytest.fixture
    def tools(self):
        """Set up tools for testing."""
        mcp = MagicMock(spec=FastMCP)
        
        stored_tools = {}
        
        def mock_tool_decorator(*args, **kwargs):
            def decorator(func):
                stored_tools[func.__name__] = func
                return func
            return decorator
        
        mcp.tool = mock_tool_decorator
        
        # Register tools — new API only takes mcp
        with patch('percival_imap_mcp.tools.get_client_from_context') as mock_get_client:
            imap_client = MagicMock()
            mock_get_client.return_value = imap_client
            register_tools(mcp)
        
        return stored_tools, imap_client

    @pytest.fixture
    def mock_context(self):
        """Create a mock context for testing."""
        context = MagicMock(spec=Context)
        return context

    @pytest.mark.asyncio
    async def test_draft_reply_tool_returns_refactoring_message(self, tools, mock_context):
        """Test that draft_reply currently returns the refactoring status."""
        tools_dict, imap_client = tools
        
        draft_reply = tools_dict["draft_reply"]
        
        with patch('percival_imap_mcp.tools.get_client_from_context') as mock_get_client:
            mock_get_client.return_value = imap_client
            
            result = await draft_reply(
                folder="INBOX",
                uid=1,
                reply_body="This is my reply",
                ctx=mock_context
            )
            
            # Currently the tool returns a refactoring message
            assert result["status"] == "error"
            assert "refactored" in result["message"].lower()
