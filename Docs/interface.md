---

# 🚀 percival.OS 0.2.0 — Interface Guide

## Overview

percival.OS 0.2.0 uses **nanobot 0.2.0** with integrated WebUI — the WebUI is served natively through the **WebSocket channel** inside the unified **gateway** process. No separate `nanobot-webui` module is needed.

---

## CLI Commands

All commands use the unified `nanobot` command:

```bash
# Agent interactions
nanobot agent                    # Start interactive chat
nanobot onboard                 # Initial setup wizard
nanobot status                  # Check system status

# Gateway (serves WebUI + WebSocket + all channels)
nanobot gateway                 # Start unified gateway process

# REST API
nanobot api                     # Start REST API server

# MCP servers
nanobot mcp list                # List configured MCP servers
nanobot mcp add <server>        # Add MCP server
nanobot mcp remove <server>     # Remove MCP server
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NANOBOT_CONFIG` | `~/.nanobot/config.json` | Config file path |
| `WORKSPACE_DIR` | `/DATA/AppData/nanobot/workspace` | Agent workspace |
| `TZ` | `UTC` | Timezone |

> **Note:** WebUI port and host are configured via the `websocket` section in `config.json`, not via environment variables.

---

## WebUI Access

* **URL:** `http://<your-host>:18780`
* **Authentication:** Token-based (configured in `config.json` → `channels.websocket.token`)
* **Default Token:** `percival` (saved in browser `localStorage` after first entry)

> **Security:** Change the default token in your `config.json` for production use.

---

## Docker Deployment

```bash
# Build
./build_and_export.sh --arch arm64

# Run
docker run -d -p 18780:18780 -v /DATA:/DATA percival-os:arm64
```

The container starts `nanobot gateway` via supervisord as a single unified process.
The gateway serves the WebUI through the WebSocket channel on port 18780.