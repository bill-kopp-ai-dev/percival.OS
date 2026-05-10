# 🤖 percival.OS - Personal Agentic Operating System
**Version 0.0.1 (Dev)**

[![Build Status](https://img.shields.io/badge/build-active-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/platform-ARM64%20|%20AMD64-blue.svg)]()
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)]()
[![Language](https://img.shields.io/badge/language-Python-yellow.svg)]()

Welcome to **percival.OS**, an advanced, self-hosted Agentic Operating System (AOS) built upon the robust foundation of the [Nanobot](https://github.com/Nanobot) project. 

percival.OS is designed to be your secure, easy-to-use personal AI operating system. With out-of-the-box configurations, it provides an immediate, frictionless experience for most daily scenarios, bringing the power of autonomous AI agents directly to your own infrastructure.

---

## 🛡️ Security, Privacy & Data Governance

In an era where personal and professional data is constantly harvested by Big Tech, percival.OS takes a definitive stand. 

Built specifically to run on personal home servers (like CasaOS), it ensures that **your data never leaves your infrastructure**. Our core philosophy revolves around absolute security, strict data governance, and user anonymity. 

### 🎯 Who is this for?
percival.OS is the ultimate AI companion for professionals who handle sensitive information and care deeply about data security, including:
- ⚖️ **Lawyers** managing confidential case files.
- 🩺 **Doctors and Healthcare Professionals** handling patient data.
- 📊 **Accountants and Financial Advisors**.
- 🏢 **Small Business Owners and Executives**.
- 🔒 **Anyone** who values privacy and refuses to compromise their digital sovereignty.

---

## 🧩 Core Modules

The operating system is built upon two foundational pillars:

- **[Nanobot Agent Core](Docs/Nanobot/README.md)**: The brain of the operation. It handles LLM interactions, memory management, and reasoning loops. It serves as the orchestrator that decides when and how to use the available MCP tools.
- **[Nanobot WebUI](Docs/Nanobot-WebUI/README.md)**: The modern, intuitive Graphical User Interface. Designed to be responsive and accessible, it allows users to interact with their agent seamlessly across desktop and mobile devices.

---

## 🔌 The MCP Server Ecosystem

percival.OS significantly expands the original Nanobot capabilities by integrating a powerful suite of **Model Context Protocol (MCP)** servers. These customized, secure, and fully integrated servers act as specialized "skills", expanding the agent's capabilities exponentially while keeping operations strictly local or within governed boundaries.

Here are the built-in MCP servers available in this release:

- 🧠 **[Mempalace](Docs/MCP-Servers/mempalace/README.md)**: Advanced contextual memory and vector indexing server. It automatically mines conversation history and documents to provide the agent with long-term memory and context awareness.
- 🔎 **[Percival Deep Research](Docs/MCP-Servers/percival-deep-research/README.md)**: Empowers the agent to perform comprehensive, multi-step web searches and data aggregation for complex research tasks.
- 🏢 **[Google Workspace](Docs/MCP-Servers/google_workspace_mcp/README.md)**: Seamless integration with Google Docs, Sheets, and Calendar, allowing the agent to manage your schedule and documents securely.
- 👁️ **[Merlin CV](Docs/MCP-Servers/merlin_cv_mcp/README.md)** & **[Percival Vision](Docs/MCP-Servers/percival_vision_mcp/README.md)**: Advanced computer vision capabilities. These servers allow the agent to analyze images, read screens, and understand visual context.
- 🎨 **[Image Creator](Docs/MCP-Servers/percival_image_creator_mcp/README.md)**: Enables the agent to generate AI images based on user prompts directly within the chat interface.
- 📝 **[Percival Notes](Docs/MCP-Servers/percival-notes-mcp/README.md)**: A secure, local note-taking and management system for the agent to store and retrieve important structured information.
- 🗺️ **[Percival OSM](Docs/MCP-Servers/percival-osm/README.md)**: OpenStreetMap integration, providing the agent with robust geographic and location-based data querying capabilities.
- 💻 **[Percival Ubuntu](Docs/MCP-Servers/percival-ubuntu-mcp/README.md)**: Allows the agent to execute secure bash commands and manage the local host operating system, essential for an Agentic OS.
- 🌤️ **[Percival Weather](Docs/MCP-Servers/percival-weather-mcp/README.md)**: Real-time weather tracking and forecasting integration.
- 🏛️ **[Internet Archive](Docs/MCP-Servers/percival-internetarchive-mcp/README.md)**: Direct integration with the Internet Archive for historical data retrieval and research.

### 🏗️ Application Structure

Our modular architecture organizes these components cleanly:

```text
percival.OS_Dev/
├── 📂 nanobot/                # 🧠 Nanobot Agent Core
├── 📂 nanobot-webui/          # 🎨 Modern Graphical User Interface
├── 📂 mcp_servers/            # 🔌 The MCP Server Ecosystem
│   ├── 📂 google_workspace_mcp/   
│   ├── 📂 percival-deep-research/ 
│   ├── 📂 mempalace/
│   └── ... (all servers listed above)
├── 📂 Docs/                   # 📚 Centralized Project Documentation
├── 📄 Dockerfile              # 🐳 Unified Production Dockerfile
├── 📄 supervisord.conf        # ⚙️ Internal Process Orchestrator
└── 📄 build_and_export.sh     # 🚀 Multi-architecture build script
```

---

## ⚙️ Orchestration and Initialization

percival.OS adopts a robust initialization strategy tailored for NAS environments like CasaOS:

1. **Zero-Config Memory Indexing**: On first boot, the system automatically runs a vector indexing of conversation memories and user documents (via Mempalace), ensuring an immediate ready-to-use experience.
2. **Unified Process Orchestration**: Using **Supervisor**, the entire stack is managed as a unified process. A single command (`nanobot-webui start`) brings up the AI Core, the WebUI, and Messaging Gateways simultaneously.

---

## 🛠️ Build & Deployment

The system utilizes **Docker Buildx** with **QEMU** support to ensure percival.OS runs flawlessly on both ARM-based devices (like Raspberry Pi) and standard Cloud/PC servers (AMD64).

### Multi-Architecture Build

Use the `build_and_export.sh` script to generate the deployment images:

```bash
# For Raspberry Pi (ARM64) - Primary target for CasaOS
sudo ./build_and_export.sh --arch arm64

# For PC/Cloud (AMD64)
sudo ./build_and_export.sh --arch amd64

# Complete build for all platforms
sudo ./build_and_export.sh --arch all
```

> [!TIP]
> The generated `.tar` file will be automatically exported to the `../nanobot-installer/` directory, ready for final deployment.

---

## 📚 Documentation

We maintain a highly organized, centralized documentation repository. Please check the `Docs/` folder in the project root to find architectural designs, deployment guides, and specific manuals for every MCP server and core component.
