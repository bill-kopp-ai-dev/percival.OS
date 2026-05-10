# Percival Ubuntu MCP Server

> 🔒 Security-first MCP server for safe Ubuntu operations, optimized for Nanobot workflows.

Percival Ubuntu MCP Server is an evolution of the original Ubuntu MCP server, focused on production agent workflows (especially Nanobot), stronger security controls, and standardized packaging/runtime (`uv` + `pyproject.toml` + `FastMCP`).

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Security Focused](https://img.shields.io/badge/security-focused-green.svg)](#security-features)
[![MCP Compatible](https://img.shields.io/badge/MCP-compatible-blue.svg)](https://modelcontextprotocol.io/)

## 📌 Project Origin

This project is directly derived from **Secure Ubuntu MCP Server** (the original/base project).  
Original project reference: `https://github.com/yourusername/secure-ubuntu-mcp` (replace with the official URL if different).  
This fork (`percival-ubuntu-mcp`) preserves functional compatibility while adding security, observability, and Nanobot-focused improvements.

## ✅ What's Improved in This Fork

### Nanobot-Oriented Optimization
- Default **compact mode** response profile to reduce token usage and automation latency.
- Unified tool contract: `{"ok": true/false, "data"/"error"}`.
- Per-tool `detailed` switch for explicit full-payload responses.
- Operational status tool (`get_server_status`) with metrics for agent decisioning and self-correction.

### Security Hardening
- Path validation with safe canonical resolution and traversal/symlink-abuse blocking.
- Command validation with allowlist/denylist controls, injection-pattern blocking, and shell execution disabled by default.
- Tool output treated as **untrusted content** with `security_notice` metadata.
- Audit logging with secret-redaction options and payload size limits.

### Continuous Security & Rollout Controls
- CI gates for tests, built-in security checks, and secret scanning.
- Canary/preflight rollout script for controlled deployments.
- Rollout and rollback playbook for production operations.

### Standardization
- Standardized on `uv`, `pyproject.toml`, and `FastMCP`.
- Official package entrypoint (`uv run percival-ubuntu-mcp`).

## ✨ Key Features

### 🛡️ Security-First Architecture
- **Path traversal protection** - Symlink resolution with allowlist/denylist controls
- **Command sanitization** - Shell injection prevention with safe argument parsing
- **Resource limits** - File size, execution timeouts, and output size controls
- **Comprehensive audit logging** - All operations logged with user attribution
- **Defense in depth** - Multiple security layers with fail-safe defaults

### 🎯 Core Capabilities
- **File Operations** - Read, write, and list directories with permission validation
- **Command Execution** - Safe shell command execution with whitelist/blacklist filtering
- **System Information** - OS details, memory, and disk usage monitoring
- **Package Management** - APT package search and listing (installation requires explicit config)

### 🏗️ Production Ready
- **Modular design** with clear separation of concerns
- **Comprehensive error handling** with meaningful error messages
- **Extensive test suite** including security validation tests
- **Configurable policies** for different use cases and environments
- **Zero-dependency security** - Core security doesn't rely on external packages

## 🚀 Quick Start

### Prerequisites
- Ubuntu 18.04+ (tested on 20.04, 22.04, 24.04)
- Python 3.11 or higher
- `uv`
- Standard Unix utilities (ls, cat, echo, etc.)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/percival-ubuntu-mcp.git
cd percival-ubuntu-mcp

# Sync dependencies
uv sync --dev

# Verify installation with built-in tests
uv run python -m percival_ubuntu_mcp --test
```

### Basic Usage

```bash
# Start with secure policy (recommended)
uv run python -m percival_ubuntu_mcp --policy secure

# Start with development policy (more permissive)
uv run python -m percival_ubuntu_mcp --policy dev

# Test security measures
uv run python -m percival_ubuntu_mcp --security-test
```

Legacy compatibility: `python main.py ...` still works as a wrapper, but the
canonical runtime is `python -m percival_ubuntu_mcp` (or `uv run percival-ubuntu-mcp`).

### Nanobot Profile

This release introduces a nanobot-oriented response profile:

- **Compact mode is default** (`UBUNTU_MCP_RESPONSE_MODE=compact`)
- Tools keep the unified contract (`{"ok": true/false, "data"/"error"}`)
- High-volume tools now return concise summaries by default
- Use `detailed=true` in tool calls (or `UBUNTU_MCP_RESPONSE_MODE=detailed`) when full payloads are required

Recommended `mcpServers` entry for nanobot:

```json
{
  "tools": {
    "mcpServers": {
      "percival-ubuntu": {
        "command": "uv",
        "args": [
          "run",
          "--directory",
          "/absolute/path/to/percival-ubuntu-mcp",
          "percival-ubuntu-mcp",
          "--policy",
          "secure"
        ],
        "toolTimeout": 90,
        "enabledTools": [
          "list_directory",
          "read_file",
          "write_file",
          "get_system_info",
          "get_server_status"
        ],
        "env": {
          "UBUNTU_MCP_RESPONSE_MODE": "compact",
          "UBUNTU_MCP_AUDIT_JSON": "true",
          "MCP_LOG_LEVEL": "INFO"
        }
      }
    }
  }
}
```

### Observability Profile

This release adds runtime observability for nanobot-driven automation:

- `get_server_status()` returns uptime, policy snapshot, and per-tool telemetry
- per-tool metrics include `calls`, `errors`, and latency aggregates
- audit logs support JSON lines with `UBUNTU_MCP_AUDIT_JSON=true`
- audit payloads redact common secrets by default
- command/package outputs include `security_notice` to signal untrusted content
- critical mode keeps `enabledTools` minimal; add `execute_command`/APT tools only by explicit opt-in

## 🔧 Integration

### Claude Desktop

#### Getting Claude Desktop on Linux

**Official Support**: Claude Desktop doesn't officially support Linux, but the community has created solutions!

**Recommended Method**: Use the community Debian package by @aaddrick:

```bash
# Download and install Claude Desktop for Linux
wget https://github.com/aaddrick/claude-desktop-debian/releases/latest/download/claude-desktop_latest_amd64.deb
sudo dpkg -i claude-desktop_latest_amd64.deb
sudo apt-get install -f  # Fix any dependency issues
```

For other methods and troubleshooting, see: https://github.com/aaddrick/claude-desktop-debian

#### Configuration

Once Claude Desktop is installed, add to your configuration (`~/.config/claude-desktop/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "percival-ubuntu": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/percival-ubuntu-mcp",
        "percival-ubuntu-mcp",
        "--policy",
        "secure"
      ],
      "env": {
        "MCP_LOG_LEVEL": "INFO"
      }
    }
  }
}
```

> ⚠️ **Important**: Use absolute paths and pin the server directory passed in `--directory`

**Verification**: After restarting Claude Desktop, you should see "percival-ubuntu" listed as a connected server, and Claude will have access to system control tools.

### Other MCP Clients

The server implements the standard MCP protocol and works with any MCP-compatible client:

```python
# Example with mcp Python client
import asyncio
from mcp.client import ClientSession

async def example():
    # Connect to the server
    # Implementation depends on your MCP client
    pass
```

## 🛡️ Security Policies

### Secure Policy (Default)
Recommended for production and untrusted environments:

- **Allowed Paths**: `~/`, `/tmp`, `/var/tmp`
- **Forbidden Paths**: `/etc`, `/root`, `/boot`, `/sys`, `/proc`, `/dev`, `/usr`, `/bin`, `/sbin`
- **Command Whitelist**: `ls`, `cat`, `echo`, `pwd`, `whoami`, `date`, `grep`, `apt` (search/list only)
- **Resource Limits**: 1MB files, 15s timeouts, 256KB output
- **Sudo**: Disabled
- **Shell Execution**: Disabled (uses safe direct execution)

### Development Policy
More permissive for development environments:

- **Additional Allowed Paths**: `/opt`, `/usr/local`
- **Fewer Restrictions**: Access to more system areas
- **Larger Limits**: 10MB files, 60s timeouts, 1MB output
- **More Commands**: Most development tools allowed
- **Sudo**: Still disabled by default (can be enabled)

### Custom Policies

Create your own security policy:

```python
from percival_ubuntu_mcp.server import SecurityPolicy

custom_policy = SecurityPolicy(
    allowed_paths=["/your/custom/paths"],
    forbidden_paths=["/sensitive/areas"],
    allowed_commands=["safe", "commands"],
    forbidden_commands=["dangerous", "commands"],
    max_command_timeout=30,
    allow_sudo=False,  # Use with extreme caution
    audit_actions=True
)
```

## 🔍 Available Tools

### File Operations
- `list_directory(path)` - List directory contents with metadata
- `read_file(file_path)` - Read file contents with size validation
- `write_file(file_path, content, create_dirs=False)` - Write with atomic operations

### System Operations
- `execute_command(command, working_dir=None)` - Execute shell commands safely
- `get_system_info()` - Get OS, memory, and disk information
- `get_server_status()` - Get uptime, policy summary, and per-tool metrics

### Package Management
- `search_packages(query)` - Search APT repositories
- `install_package(package_name)` - Check package availability (listing only)

## 🔒 Security Features

### Protection Against Common Attacks

**Path Traversal Prevention**:
```bash
# These are all blocked:
../../../etc/passwd
/etc/passwd
/tmp/../etc/passwd
symlinks_to_sensitive_files
```

**Command Injection Prevention**:
```bash
# These are all blocked:
echo hello; rm -rf /
echo `cat /etc/passwd`
echo $(whoami)
ls | rm -rf /
```

**Resource Exhaustion Protection**:
- File size limits prevent memory exhaustion
- Execution timeouts prevent hanging processes
- Output size limits prevent log flooding
- Directory listing limits prevent enumeration attacks

### Audit Trail

All operations are logged with:
- User attribution
- Timestamp and operation type
- Full path resolution
- Success/failure status
- Security violation details

## 🧪 Testing

### Functionality Tests
```bash
# Test core functionality
uv run python -m percival_ubuntu_mcp --test
```

### Security Validation
```bash
# Run comprehensive security tests
uv run python -m percival_ubuntu_mcp --security-test
```

### Manual Testing
```bash
# Test MCP protocol directly
uv run python test_client.py --simple
```

### Continuous Security Gates (S4.3)
```bash
# Required local gates (same family used in CI)
uv run --dev python -m pytest -q
uv run python -m percival_ubuntu_mcp --security-test
uv run python scripts/secret_scan.py
timeout 8s uv run python -m percival_ubuntu_mcp --policy secure
```

### Canary Rollout (S4.3)
```bash
# Preflight only
./scripts/rollout_canary.sh --preflight-only

# Full local canary smoke + operator checklist
./scripts/rollout_canary.sh
```

Detailed playbook: [docs/ROLL_OUT_S4_3.md](docs/ROLL_OUT_S4_3.md)

## 📊 Example Usage

Once integrated with an AI assistant:

**System Monitoring**:
> "Check my system status and disk space"

**File Management**:
> "List the files in my home directory and show me the largest ones"

**Development Tasks**:
> "Check if Python is installed and show me the version"

**Log Analysis**:
> "Look for any error files in my project directory"

## ⚙️ Configuration

### Environment Variables
- `MCP_LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `UBUNTU_MCP_RESPONSE_MODE` - `compact` (default) or `detailed`
- `UBUNTU_MCP_AUDIT_ENABLED` - `true` (default) or `false`
- `UBUNTU_MCP_AUDIT_JSON` - `false` (default) or `true` for JSONL audit logs
- `UBUNTU_MCP_AUDIT_LOG_FILE` - Audit log destination (default: `/tmp/ubuntu_mcp_audit.log`)
- `UBUNTU_MCP_AUDIT_REDACT_SENSITIVE` - `true` (default) masks API keys/tokens in audit events
- `UBUNTU_MCP_AUDIT_MAX_FIELD_LENGTH` - Max chars stored per audit field (default: `256`)

### Runtime Configuration
Runtime behavior is configured via CLI flags and environment variables:

- `--policy secure|dev`
- `--log-level DEBUG|INFO|WARNING|ERROR`
- `UBUNTU_MCP_*` audit/response environment variables listed above

## 🛠️ Development

### Adding New Tools

```python
@mcp.tool("your_tool_name")
async def your_tool(param: str) -> str:
    """Tool description for AI assistant"""
    try:
        # Use controller methods for safe operations
        result = controller.safe_operation(param)
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)}, indent=2)
```

### Extending Security

```python
def create_custom_policy() -> SecurityPolicy:
    """Create a custom security policy"""
    return SecurityPolicy(
        allowed_paths=["/your/paths"],
        forbidden_commands=["dangerous", "commands"],
        # ... other settings
    )
```

## 🔧 Troubleshooting

### Common Issues

**"Server appears to hang"**
- This is normal! MCP servers run continuously and communicate via stdio
- The server is waiting for MCP protocol messages

**"ModuleNotFoundError: No module named 'mcp'"**
- Run `uv sync --dev` in the project directory
- For desktop clients, prefer `uv run --directory ... percival-ubuntu-mcp ...`

**"SecurityViolation" errors**
- Check if the path/command is allowed by your security policy
- Review audit logs at `/tmp/ubuntu_mcp_audit.log`
- Consider using development policy for testing

**"Permission denied" errors**
- Verify your user has access to the requested paths
- Check file/directory permissions with `ls -la`

### Debug Mode

```bash
# Enable verbose logging
uv run python -m percival_ubuntu_mcp --log-level DEBUG --policy secure

# Check audit logs
tail -f /tmp/ubuntu_mcp_audit.log
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes with tests
4. Ensure all tests pass: `uv run python -m percival_ubuntu_mcp --test && uv run python -m percival_ubuntu_mcp --security-test`
5. Submit a pull request

### Code Standards
- Follow PEP 8 style guidelines
- Add type hints for all public functions
- Include comprehensive docstrings
- Write tests for new functionality
- Maintain security-first principles

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔐 Security Disclosure

If you discover a security vulnerability, please email [radjackbartok@proton.me] instead of creating a public issue. We take security seriously and will respond promptly.

## 🙏 Acknowledgments

- [Model Context Protocol](https://modelcontextprotocol.io/) team for the excellent protocol
- Security researchers and the infosec community for best practices
- Python security community for ongoing guidance

## 📈 Roadmap

- [ ] **Enhanced Logging** - Structured JSON logging with more context
- [ ] **Container Support** - Docker integration and container-aware policies  
- [ ] **Network Tools** - Safe networking utilities (ping, traceroute, etc.)
- [ ] **Process Management** - Safe process monitoring and control
- [ ] **Configuration UI** - Web interface for policy management
- [ ] **Integration Tests** - Comprehensive end-to-end testing
- [ ] **Performance Optimization** - Caching and performance improvements
- [ ] **Multi-User Support** - Role-based access controls

---

**Made for the security-conscious AI community**

> 💡 **Pro Tip**: Start with the secure policy and gradually increase permissions as needed. It's easier to add permissions than to recover from a security incident!
