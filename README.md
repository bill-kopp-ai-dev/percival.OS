# 🤖 percival.OS 0.2.0 — Personal Agentic Operating System

**Version 0.2.0** | Based on [Nanobot](https://github.com/HKUDS/nanobot) v0.2.0

[![Build Status](https://img.shields.io/badge/build-active-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/platform-ARM64%20|%20AMD64-blue.svg)]()
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)]()
[![Language](https://img.shields.io/badge/language-Python-yellow.svg)]()

---

> [!WARNING]
> 🚧 **This project is undergoing a complete refactor toward version 1.0.**
>
> Expect breaking changes: MCP server layouts, `pyproject.toml` workspace
> structure, dependency names, and runtime paths (`mempalace` is being
> deprecated in favor of `percival-collective-memory`). The current code
> is **unstable** — do not pin to a tag for production. Track `main`
> only if you need the latest changes, and expect `uv lock` / lockfile
> shifts between commits. Do not reference this project from private or
> non-public forks until 1.0 lands.

---

## 🎯 Overview

**percival.OS** is a secure, self-hosted **Agentic Operating System (AOS)** built on [Nanobot](https://github.com/HKUDS/nanobot) 0.2.0. This version features a **native integrated WebUI** — no separate `nanobot-webui` module required.

### Key Features

- **Integrated WebUI**: Modern chat interface built directly into nanobot 0.2.0
- **Privacy-First**: All data stays on your infrastructure (CasaOS, home servers)
- **MCP Ecosystem**: 14+ specialized Model Context Protocol servers
- **Multi-Architecture**: Runs on ARM64 (Raspberry Pi) and AMD64 (cloud/PC)
- **Zero-Config Memory**: Mempalace auto-indexes conversations and documents on first run

---

## 🏗️ Architecture

```
percival.OS/
├── nanobot/                   # 🧠 Agent Core (v0.2.0 with native WebUI)
│   ├── nanobot/              # Agent loop, tools, memory, providers
│   ├── bridge/               # WhatsApp/Weixin protocol bridge
│   └── webui/                # Integrated WebUI (built-in, no separate module)
├── mcp_servers/              # 🔌 MCP Server Ecosystem
│   ├── mempalace/            # Advanced vector memory
│   ├── percival-deep-research/
│   ├── percival-imap-mcp/
│   └── ... (12 more servers)
├── Docs/                     # 📚 Documentation
├── Dockerfile                # 🐳 Production build
├── supervisord.conf          # ⚙️ Process orchestration
├── build_and_export.sh       # 📦 Build script
└── entrypoint.sh             # 🚀 Initialization
```

---

## 🔌 MCP Servers

| Server | Purpose |
|--------|---------|
| **mempalace** | Contextual memory & vector indexing |
| **percival-deep-research** | Multi-step web research |
| **percival-imap-mcp** | Email via IMAP |
| **percival-agentmail-mcp** | Autonomous email inbox |
| **percival-khan-calendar** | Local calendar (khal) |
| **merlin_cv_mcp** | OpenCV image/video processing |
| **percival_vision_mcp** | Computer vision & OCR |
| **percival-osm** | OpenStreetMap integration |
| **percival-ubuntu-mcp** | Secure bash commands |
| **percival-weather-mcp** | Weather data |
| **percival-notes-mcp** | Secure note-taking |
| **percival-image-creator-mcp** | AI image generation |
| **percival-internetarchive-mcp** | Internet Archive access |

---

## 🚀 Quick Start

### Development

```bash
# Install dependencies
uv sync

# Run the unified gateway (serves WebUI + WebSocket + Telegram)
nanobot gateway
```

### Docker Build

**⚠️ IMPORTANT: Do NOT use sudo to run the build script!**

```bash
# Build for ARM64 (Raspberry Pi/CasaOS)
./build_and_export.sh --arch arm64

# Build for AMD64 (PC/Cloud)
./build_and_export.sh --arch amd64

# Build for all platforms
./build_and_export.sh --arch all
```

**Output:** Built images are exported to `../nanobot-installer/` as `percival-os-{arch}.tar`

**Troubleshooting:**
- If you get "Permission denied", ensure the script has execute permission: `chmod +x build_and_export.sh`
- If Docker requires sudo, add your user to the docker group: `sudo usermod -aG docker $USER` (then logout/login)
- Never run `./build_and_export.sh` with sudo — it will fail with "EUID=0" check

### Docker Installation (CasaOS)

1. Copy the generated `.tar` file to your CasaOS device
2. Use the [nanobot-installer](https://github.com/bill-kopp-ai-dev/nanobot-installer) repository:

```bash
cd nanobot-installer
sudo bash install.sh --skip-pull
```

### Docker Run (Manual)

```bash
# Load the image
docker load < percival-os-arm64.tar

# Run the container
docker run -d \
  --name percival-os \
  -p 18780:18780 \
  -p 18790:18790 \
  -v /DATA:/DATA \
  percival-os:arm64
```

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NANOBOT_DIR` | `/DATA/AppData/nanobot/.nanobot` | Config directory |
| `WORKSPACE_DIR` | `/DATA/AppData/nanobot/workspace` | Agent workspace |
| `PERCIVAL_OS_DEV_PATH` | `/app` | Path to source code (for MCP servers) |
| `WEBUI_PORT` | `18780` | WebUI HTTP port (WebSocket channel) |
| `WEBUI_HOST` | `0.0.0.0` | WebUI bind address |
| `WEBUI_TOKEN` | `percival` | WebUI access token (saved in browser) |
| `TZ` | `America/Sao_Paulo` | Timezone |

---

## � Related Repositories

| Repository | Purpose |
|------------|---------|
| **[user_config_scripts](https://github.com/bill-kopp-ai-dev/user_config_scripts)** | Generate personalized agent configs |
| **[nanobot-config](https://github.com/bill-kopp-ai-dev/nanobot-config)** | User config output (git-push to CasaOS) |
| **[nanobot-installer](https://github.com/bill-kopp-ai-dev/nanobot-installer)** | Docker installation scripts |

---

## �📚 Documentation

- [Nanobot Documentation](./nanobot/docs/)
- [MCP Servers](./mcp_servers/)
- [Docker Deployment](./Docs/Deployment/)

---

## 🛡️ Security & Privacy

percival.OS is designed for professionals handling sensitive data:
- Lawyers, doctors, accountants, executives
- Self-hosted — data never leaves your infrastructure
- Secure bash execution with sandboxing
- Hardened MCP server configurations

---

## 🔧 Configuration Files

### Agent Configuration (CasaOS)

After installation, configure the agent via [nanobot-config](https://github.com/bill-kopp-ai-dev/nanobot-config):

```bash
# On your development machine
cd user_config_scripts
uv run build_agent.py

# Commit and push
cd ../nanobot-config
git add nanobot_lets-go/
git commit -m "Update config"
git push

# On CasaOS
cd nanobot-config
sudo bash setup.sh
```

### Key Files

| File | Description |
|------|-------------|
| `.nanobot/config.json` | Main agent configuration |
| `.nanobot/cron/jobs.json` | Scheduled jobs |
| `workspace/SOUL.md` | Agent persona |
| `workspace/USER.md` | User profile |
| `workspace/MCP-WIKI.md` | MCP server documentation |

---

*Developed with ❤️ by Bill Kopp - percival.OS v0.2.0*