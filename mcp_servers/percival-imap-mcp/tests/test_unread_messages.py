"""Tests for unread message retrieval functionality.

NOTE: The `get_unread_messages` method was removed during the refactoring.
Unread message retrieval is now done via the `search_emails` tool with 
criteria="unseen". These tests verify the underlying search functionality.
"""

import pytest
from unittest.mock import MagicMock
from percival_imap_mcp.imap_client import ImapClient
from percival_imap_mcp.config import ImapConfig
from percival_imap_mcp.models import Email, EmailAddress, EmailContent


def test_search_unseen_messages():
    """Test searching for unseen messages via the search method."""
    client = ImapClient(ImapConfig(host="localhost", port=993, username="test"))
    client.connected = True
    client.client = MagicMock()
    
    # Mock the IMAP search to return UIDs
    client.client.search.return_value = [103, 102, 101]
    client.client.select_folder.return_value = {}
    
    result = client.search("unseen", folder="INBOX")
    
    # Results should be sorted reverse (newest first)
    assert result == [103, 102, 101]


def test_search_with_pagination():
    """Test searching with limit and offset."""
    client = ImapClient(ImapConfig(host="localhost", port=993, username="test"))
    client.connected = True
    client.client = MagicMock()
    
    # Return 5 UIDs
    client.client.search.return_value = [105, 104, 103, 102, 101]
    client.client.select_folder.return_value = {}
    
    result = client.search("unseen", folder="INBOX", limit=2, offset=1)
    
    # Should skip first, take 2
    assert len(result) == 2


def test_search_empty_folder():
    """Test searching in an empty folder."""
    client = ImapClient(ImapConfig(host="localhost", port=993, username="test"))
    client.connected = True
    client.client = MagicMock()
    
    client.client.search.return_value = []
    client.client.select_folder.return_value = {}
    
    result = client.search("unseen", folder="INBOX")
    
    assert result == []
    assert len(result) == 0
