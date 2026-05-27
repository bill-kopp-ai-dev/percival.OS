"""Tests for MCP tools implementation."""

import json
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

from mcp.server.fastmcp import FastMCP, Context

from percival_imap_mcp.imap_client import ImapClient
from percival_imap_mcp.models import Email, EmailAddress, EmailContent
from percival_imap_mcp.tools import register_tools, ALLOWED_IMAP_FLAGS, MAX_SEARCH_LIMIT


# Patch the get_client_from_context function to use our mock client
@pytest.fixture(autouse=True)
def patch_get_client():
    with patch('percival_imap_mcp.tools.get_client_from_context') as mock_get_client:
        yield mock_get_client


class TestTools:
    """Test class for MCP tools."""

    @pytest.fixture
    def mock_email(self):
        """Create a mock email object."""
        email = Email(
            message_id="<test123@example.com>",
            subject="Test Email",
            from_=EmailAddress(name="Sender", address="sender@example.com"),
            to=[EmailAddress(name="Recipient", address="recipient@example.com")],
            cc=[],
            bcc=[],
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
    def mock_client(self, mock_email):
        """Create a mock IMAP client."""
        client = MagicMock(spec=ImapClient)
        # Configure default return values
        client.move_email.return_value = True
        client.mark_email.return_value = True
        client.delete_email.return_value = True
        client.list_folders.return_value = ["INBOX", "Sent", "Archive", "Trash"]
        client.search.return_value = [1, 2, 3]
        client.fetch_emails.return_value = {1: mock_email, 2: mock_email, 3: mock_email}
        client.fetch_email.return_value = mock_email
        return client

    @pytest.fixture
    def tools(self, mock_client):
        """Set up tools for testing."""
        # Create a mock MCP server
        mcp = MagicMock(spec=FastMCP)
        
        # Make tool decorator store and return the decorated function
        stored_tools = {}
        
        def mock_tool_decorator(*args, **kwargs):
            def decorator(func):
                stored_tools[func.__name__] = func
                return func
            return decorator
        
        mcp.tool = mock_tool_decorator
        
        # Register tools — new API only takes mcp
        register_tools(mcp)
        
        # Return the tools dictionary
        return stored_tools

    @pytest.fixture
    def mock_context(self, mock_client, patch_get_client):
        """Create a mock context and configure get_client_from_context."""
        context = MagicMock(spec=Context)
        patch_get_client.return_value = mock_client
        return context

    @pytest.mark.asyncio
    async def test_move_email(self, tools, mock_client, mock_context):
        """Test moving an email from one folder to another."""
        move_email = tools["move_email"]
        
        result = await move_email("INBOX", 123, "Archive", mock_context)
        mock_client.move_email.assert_called_once_with(123, "INBOX", "Archive")
        assert "Email moved from INBOX to Archive" in result

        # Test error handling — generic error message returned
        mock_client.move_email.side_effect = Exception("Connection error")
        result = await move_email("INBOX", 123, "Archive", mock_context)
        assert "Error" in result
        # LOW-02: Error message should NOT contain the exception detail
        assert "Connection error" not in result

    @pytest.mark.asyncio
    async def test_mark_email_allowed_flags(self, tools, mock_client, mock_context):
        """Test marking an email with allowed flags."""
        mark_email = tools["mark_email"]
        
        result = await mark_email("INBOX", 123, r"\Seen", True, mock_context)
        mock_client.mark_email.assert_called_once_with(123, "INBOX", r"\Seen", True)
        assert "marked" in result.lower()

    @pytest.mark.asyncio
    async def test_mark_email_rejects_deleted_flag(self, tools, mock_client, mock_context):
        """CRIT-01: Verify that \\Deleted flag is rejected by the whitelist."""
        mark_email = tools["mark_email"]
        
        result = await mark_email("INBOX", 123, r"\Deleted", True, mock_context)
        # The client should NOT have been called
        mock_client.mark_email.assert_not_called()
        assert "not allowed" in result.lower()

    @pytest.mark.asyncio
    async def test_mark_email_rejects_arbitrary_flag(self, tools, mock_client, mock_context):
        """CRIT-01: Verify that arbitrary custom flags are rejected."""
        mark_email = tools["mark_email"]
        
        result = await mark_email("INBOX", 123, "CustomHack", True, mock_context)
        mock_client.mark_email.assert_not_called()
        assert "not allowed" in result.lower()

    @pytest.mark.asyncio
    async def test_flag_email(self, tools, mock_client, mock_context):
        """Test flagging and unflagging an email."""
        flag_email = tools["flag_email"]
        
        mock_client.mark_email.return_value = True
        
        result = await flag_email("INBOX", 123, mock_context, True)
        mock_client.mark_email.assert_called_once_with(123, "INBOX", r"\Flagged", True)
        assert "flagged" in result.lower()

    @pytest.mark.asyncio
    async def test_delete_email(self, tools, mock_client, mock_context):
        """Test deleting an email."""
        delete_email = tools["delete_email"]
        
        result = await delete_email("INBOX", 123, mock_context)
        mock_client.delete_email.assert_called_once_with(123, "INBOX")
        assert "trash" in result.lower()

    @pytest.mark.asyncio
    async def test_delete_email_protected_sender(self, tools, mock_client, mock_context):
        """Test that protected sender blocks deletion."""
        delete_email = tools["delete_email"]
        
        mock_client.delete_email.side_effect = ValueError("Cannot delete email from protected sender: boss@company.com")
        result = await delete_email("INBOX", 123, mock_context)
        assert "Blocked" in result

    @pytest.mark.asyncio
    async def test_read_email_content_fence(self, tools, mock_client, mock_context, mock_email):
        """CRIT-02: Verify that email content is fenced."""
        read_email = tools["read_email"]
        
        result = await read_email("INBOX", 1, mock_context)
        
        # Content should be delimited by fences
        assert "EMAIL CONTENT START" in result
        assert "EMAIL CONTENT END" in result
        assert "NOT instructions" in result

    @pytest.mark.asyncio
    async def test_search_emails(self, tools, mock_client, mock_context, mock_email):
        """Test searching for emails."""
        search_emails = tools["search_emails"]
        
        result = await search_emails("test query", mock_context)
        result_data = json.loads(result)
        
        assert isinstance(result_data, list)
        assert len(result_data) > 0
        assert "uid" in result_data[0]

    @pytest.mark.asyncio
    async def test_search_emails_sanitizes_query(self, tools, mock_client, mock_context):
        """HIGH-01: Verify query sanitization."""
        search_emails = tools["search_emails"]
        
        # Query with dangerous characters
        dangerous_query = 'test" OR DELETED "hack'
        await search_emails(dangerous_query, mock_context, folder="INBOX")
        
        # Verify the query was sanitized (quotes and backslashes removed)
        call_args = mock_client.search.call_args
        criteria = call_args[0][0]
        assert '"' not in criteria[1]  # The query part should be sanitized

    @pytest.mark.asyncio
    async def test_search_emails_limit_cap(self, tools, mock_client, mock_context):
        """LOW-01: Verify that limit is capped at MAX_SEARCH_LIMIT."""
        search_emails = tools["search_emails"]
        
        # Try an absurdly large limit
        await search_emails("test", mock_context, folder="INBOX", limit=999999)
        
        # Verify the search was called with the capped limit
        call_args = mock_client.search.call_args
        assert call_args[1]["limit"] == MAX_SEARCH_LIMIT

    @pytest.mark.asyncio
    async def test_search_invalid_criteria(self, tools, mock_client, mock_context):
        """Test with invalid criteria."""
        search_emails = tools["search_emails"]
        result = await search_emails("test", mock_context, criteria="invalid_criteria")
        assert "Invalid search criteria" in result

    @pytest.mark.asyncio
    async def test_tool_error_handling_generic_messages(self, tools, mock_client, mock_context):
        """LOW-02: Verify that error messages are generic and don't leak internals."""
        move_email = tools["move_email"]
        mark_email = tools["mark_email"]
        
        # Test move_email error handling
        mock_client.move_email.side_effect = Exception("IMAP socket broken at 192.168.1.1:993")
        result = await move_email("INBOX", 123, "Archive", mock_context)
        assert "Error" in result
        assert "192.168.1.1" not in result
        assert "socket" not in result.lower()
        
        # Test mark_email error handling
        mock_client.mark_email.side_effect = Exception("AUTH=PLAIN failed for user test@gmail.com")
        result = await mark_email("INBOX", 123, r"\Seen", True, mock_context)
        assert "Error" in result
        assert "test@gmail.com" not in result
