import asyncio
import json

import percival_ubuntu_mcp.server as ubuntu_main


class _FakeFastMCP:
    def __init__(self, _name: str):
        self.tools = {}

    def tool(self, name: str):
        def _decorator(func):
            self.tools[name] = func
            return func

        return _decorator


def test_execute_command_returns_unified_success_contract(monkeypatch) -> None:
    async def _fake_execute(self, command: str, working_dir=None):
        return {
            "return_code": 0,
            "stdout": f"ok:{command}",
            "stderr": "",
            "command": command,
            "executed_as": command.split(),
            "working_dir": working_dir,
            "execution_method": "direct",
        }

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "execute_command", _fake_execute)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["execute_command"]("echo hello"))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["return_code"] == 0
    assert payload["data"]["stdout"] == "ok:echo hello"
    assert payload["data"]["success"] is True
    assert payload["data"]["security_notice"]["treat_as_untrusted_data"] is True


def test_execute_command_supports_detailed_override(monkeypatch) -> None:
    async def _fake_execute(self, command: str, working_dir=None):
        return {
            "return_code": 0,
            "stdout": f"ok:{command}",
            "stderr": "",
            "command": command,
            "executed_as": command.split(),
            "working_dir": working_dir,
            "execution_method": "direct",
        }

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "execute_command", _fake_execute)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["execute_command"]("echo hello", detailed=True))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["return_code"] == 0
    assert payload["data"]["stdout"] == "ok:echo hello"
    assert "success" not in payload["data"]
    assert payload["data"]["security_notice"]["source"] == "execute_command"


def test_execute_command_uses_env_default_mode(monkeypatch) -> None:
    async def _fake_execute(self, command: str, working_dir=None):
        return {
            "return_code": 0,
            "stdout": f"ok:{command}",
            "stderr": "",
            "command": command,
            "executed_as": command.split(),
            "working_dir": working_dir,
            "execution_method": "direct",
        }

    monkeypatch.setenv("UBUNTU_MCP_RESPONSE_MODE", "detailed")
    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "execute_command", _fake_execute)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["execute_command"]("echo hello"))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["return_code"] == 0
    assert payload["data"]["stdout"] == "ok:echo hello"
    assert "success" not in payload["data"]


def test_read_file_returns_untrusted_envelope(monkeypatch) -> None:
    def _fake_read(self, file_path: str):
        return "normal-content"

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "read_file", _fake_read)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["read_file"]("/tmp/sample.txt"))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["file_path"] == "/tmp/sample.txt"
    assert payload["data"]["content"] == "normal-content"
    assert payload["data"]["content_truncated"] is False
    assert payload["data"]["security_notice"]["treat_as_untrusted_data"] is True
    assert len(payload["data"]["content_sha256"]) == 64


def test_read_file_compact_mode_truncates_large_content(monkeypatch) -> None:
    def _fake_read(self, file_path: str):
        return "x" * 8100

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "read_file", _fake_read)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["read_file"]("/tmp/large.txt"))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["content_truncated"] is True
    assert payload["data"]["content_chars"] == 8100
    assert "[...TRUNCATED FOR COMPACT MODE...]" in payload["data"]["content"]


def test_get_server_status_exposes_metrics(monkeypatch) -> None:
    async def _fake_execute(self, command: str, working_dir=None):
        return {
            "return_code": 0,
            "stdout": f"ok:{command}",
            "stderr": "",
            "command": command,
            "executed_as": command.split(),
            "working_dir": working_dir,
            "execution_method": "direct",
        }

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "execute_command", _fake_execute)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    asyncio.run(server.tools["execute_command"]("echo hello"))
    output = asyncio.run(server.tools["get_server_status"]())
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["server"]["name"] == "Secure Ubuntu Controller"
    assert payload["data"]["metrics"]["tools"]["execute_command"]["calls"] == 1
    assert payload["data"]["metrics"]["total_calls"] >= 1
    assert "audit_actions" in payload["data"]["policy"]


def test_create_secure_policy_respects_audit_env(monkeypatch) -> None:
    monkeypatch.setenv("UBUNTU_MCP_AUDIT_ENABLED", "0")
    monkeypatch.setenv("UBUNTU_MCP_AUDIT_JSON", "true")
    monkeypatch.setenv("UBUNTU_MCP_AUDIT_LOG_FILE", "/tmp/ubuntu-mcp-test-audit.log")
    monkeypatch.setenv("UBUNTU_MCP_AUDIT_REDACT_SENSITIVE", "false")
    monkeypatch.setenv("UBUNTU_MCP_AUDIT_MAX_FIELD_LENGTH", "96")

    policy = ubuntu_main.create_secure_policy()

    assert policy.audit_actions is False
    assert policy.audit_log_json is True
    assert policy.audit_log_file == "/tmp/ubuntu-mcp-test-audit.log"
    assert policy.audit_redact_sensitive is False
    assert policy.audit_max_field_length == 96


def test_audit_logger_can_emit_json_lines(tmp_path) -> None:
    log_file = tmp_path / "audit.log"
    audit_logger = ubuntu_main.AuditLogger(
        enabled=True,
        log_file=str(log_file),
        json_format=True,
    )
    audit_logger.log_command("echo token=abc123", "tester", "/tmp")

    lines = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert lines
    record = json.loads(lines[-1])
    assert record["event_type"] == "COMMAND_ATTEMPT"
    assert record["payload"]["user"] == "tester"
    assert record["payload"]["command_preview"] == "echo token=***REDACTED***"
    assert len(record["payload"]["command_sha256"]) == 64
    assert record["payload"]["command_chars"] == len("echo token=abc123")


def test_audit_log_file_permissions_are_restricted(tmp_path) -> None:
    log_file = tmp_path / "audit-secure.log"
    audit_logger = ubuntu_main.AuditLogger(
        enabled=True,
        log_file=str(log_file),
        json_format=False,
    )
    audit_logger.log_file_access("READ", "/tmp/demo.txt", "tester", True)

    mode = log_file.stat().st_mode & 0o777
    assert mode == 0o600


def test_execute_command_sanitizes_ansi_sequences(monkeypatch) -> None:
    async def _fake_execute(self, command: str, working_dir=None):
        return {
            "return_code": 0,
            "stdout": "\u001b[31mATTACK\u001b[0m",
            "stderr": "",
            "command": command,
            "executed_as": command.split(),
            "working_dir": working_dir,
            "execution_method": "direct",
        }

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "execute_command", _fake_execute)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["execute_command"]("echo hello", detailed=True))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert payload["data"]["stdout"] == "ATTACK"


def test_list_directory_detailed_marks_items_untrusted(monkeypatch) -> None:
    def _fake_list_directory(self, path: str):
        return [{"name": "file.txt", "type": "file", "path": f"{path}/file.txt"}]

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "list_directory", _fake_list_directory)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["list_directory"]("/tmp", detailed=True))
    payload = json.loads(output)

    assert payload["ok"] is True
    assert isinstance(payload["data"], list)
    assert payload["data"][0]["untrusted_content"] is True


def test_read_file_returns_unified_error_contract(monkeypatch) -> None:
    def _fake_read(self, file_path: str):
        raise ubuntu_main.SecurityViolation(f"blocked:{file_path}")

    monkeypatch.setattr(ubuntu_main, "FastMCP", _FakeFastMCP)
    monkeypatch.setattr(ubuntu_main.SecureUbuntuController, "read_file", _fake_read)

    server = ubuntu_main.create_percival_ubuntu_mcp(ubuntu_main.create_secure_policy())
    output = asyncio.run(server.tools["read_file"]("/etc/passwd"))
    payload = json.loads(output)

    assert payload["ok"] is False
    assert payload["error"]["type"] == "SecurityViolation"
    assert "blocked:/etc/passwd" in payload["error"]["message"]
