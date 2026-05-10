from pathlib import Path

import pytest

from percival_ubuntu_mcp.server import (
    DEFAULT_TRUSTED_COMMAND_PATHS,
    SecurityChecker,
    SecurityPolicy,
    SecurityViolation,
    create_secure_policy,
)


def _build_checker(
    *,
    allowed_paths: list[str],
    allowed_commands: list[str],
) -> SecurityChecker:
    policy = SecurityPolicy(
        allowed_paths=allowed_paths,
        forbidden_paths=[],
        allowed_commands=allowed_commands,
        forbidden_commands=[],
        command_whitelist_mode=True,
        check_file_permissions=False,
        audit_actions=False,
        trusted_command_paths=list(DEFAULT_TRUSTED_COMMAND_PATHS),
        server_executable_paths=set(),
        system_critical_paths=set(),
    )
    return SecurityChecker(policy)


def test_absolute_command_path_with_allowed_basename_is_blocked(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["ls"])

    fake_ls = tmp_path / "ls"
    fake_ls.write_text("#!/bin/sh\necho fake\n", encoding="utf-8")
    fake_ls.chmod(0o755)

    with pytest.raises(SecurityViolation):
        checker.validate_command(str(fake_ls))


def test_path_argument_outside_allowed_paths_is_blocked(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["cat"])

    with pytest.raises(SecurityViolation):
        checker.validate_command("cat /etc/passwd")


def test_relative_path_argument_is_validated_against_working_dir(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["cat"])

    workdir = tmp_path / "workspace"
    workdir.mkdir(parents=True, exist_ok=True)
    file_path = workdir / "hello.txt"
    file_path.write_text("ok", encoding="utf-8")

    cmd_parts = checker.validate_command("cat hello.txt", str(workdir))
    assert cmd_parts == ["cat", "hello.txt"]


def test_non_path_sensitive_command_keeps_path_like_literals(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["echo"])
    cmd_parts = checker.validate_command("echo /etc/passwd")
    assert cmd_parts == ["echo", "/etc/passwd"]


def test_path_sensitive_command_allows_url_arguments(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["grep"])
    cmd_parts = checker.validate_command("grep ubuntu https://example.com")
    assert cmd_parts == ["grep", "ubuntu", "https://example.com"]


def test_find_exec_is_blocked_even_if_find_is_allowed(tmp_path: Path) -> None:
    checker = _build_checker(allowed_paths=[str(tmp_path)], allowed_commands=["find"])
    with pytest.raises(SecurityViolation):
        checker.validate_command(f"find {tmp_path} -exec /bin/echo hi {{}} \\;")


def test_secure_policy_removes_find_from_allowed_commands() -> None:
    policy = create_secure_policy()
    assert "find" not in policy.allowed_commands
