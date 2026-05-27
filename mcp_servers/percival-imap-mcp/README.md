# 🤖 Percival IMAP - percival.OS MCP

**Version 0.0.2**

[![Python](https://img.shields.io/badge/python-3.10+-yellow.svg)]()
[![MCP](https://img.shields.io/badge/mcp-server-blue.svg)]()
[![percival.OS](https://img.shields.io/badge/percival.OS-ecosystem-orange.svg)](https://github.com/bill-kopp-ai-dev/percival.OS)

## 📋 Description
**Percival IMAP** is an MCP server that enables the Nanobot agent (or any other MCP-compatible assistant) to read, search, and manage email securely via the IMAP protocol.

This server is part of the **percival.OS** ecosystem, a Personal Agentic Operating System designed for autonomy, security, and absolute privacy.

---

## 🛡️ percival.OS Principles
Like all components of `percival.OS`, this MCP server strictly follows our core principles:

- **Privacy First**: The connection is made directly between your infrastructure and the email server.
- **Data Sovereignty**: You define which folders and senders the agent can access or modify.
- **Hardened Security**: We implement *Soft Delete* (trash folder instead of permanent deletion), protection for critical senders, and automatic HTML-to-Markdown conversion to prevent malicious executions.
- **Transparency**: Open-source and auditable to ensure full governance of your data.

---

## 🚀 Features & Tools
The server offers robust tools for email management:

- `imap_read_email`: Read the content of a specific email.
- `imap_list_folders`: List folders available in the account.
- `imap_search_emails`: Search emails by criteria (sender, subject, etc.).
- `imap_draft_reply`: Create a draft reply for an email.
- `imap_move_email`: Move emails between folders.
- `imap_mark_email`: Mark email as read/unread.
- `imap_flag_email`: Add/remove flags (star, important).
- `imap_delete_email`: Move to trash (or delete permanently if configured).
- `imap_get_status`: Check connection to the IMAP server.

---

## ⚙️ Configuration in percival.OS (Nanobot)
Add the following configuration to your `~/.nanobot/config.json`:

```json
{
  "tools": {
    "mcpServers": {
      "percival_imap": {
        "command": "uv",
        "args": [
          "run",
          "--directory",
          "/path/to/percival-imap-mcp",
          "percival-imap-mcp"
        ],
        "env": {
          "IMAP_HOST": "imap.gmail.com",
          "IMAP_PORT": "993",
          "IMAP_USERNAME": "your-email@gmail.com",
          "IMAP_PASSWORD": "your-app-password",
          "IMAP_USE_SSL": "true",
          "IMAP_ALLOWED_FOLDERS": "INBOX,Sent,Archive",
          "IMAP_PROTECTED_SENDERS": "billing@bank.com,boss@company.com",
          "IMAP_TRASH_FOLDER": "[Gmail]/Trash"
        }
      }
    }
  }
}
```

---

## 🛠️ Development & Testing
This project uses `uv` for dependency management.

```bash
# Sync environment
uv sync

# Run in debug mode
uv run percival-imap-mcp --debug
```

---

## 📚 About the Project
This server is an integral module of the **percival.OS** project. It is an optimized evolution for Nanobot, focusing on connection resilience and token efficiency.

- **Main Repository**: [https://github.com/bill-kopp-ai-dev/percival.OS](https://github.com/bill-kopp-ai-dev/percival.OS)
- **License**: MIT

---
*Developed with ❤️ by the percival.OS Team*
