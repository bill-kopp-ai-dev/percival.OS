import pytest

from percival_ubuntu_mcp.server import SecurityChecker, SecurityPolicy, SecurityViolation


def _build_checker(
    *,
    allowed_paths=None,
    forbidden_paths=None,
) -> SecurityChecker:
    policy = SecurityPolicy(
        allowed_paths=allowed_paths or [],
        forbidden_paths=forbidden_paths or [],
        allowed_commands=[],
        forbidden_commands=[],
        command_whitelist_mode=False,
        check_file_permissions=False,
        audit_actions=False,
        server_executable_paths=set(),
        system_critical_paths=set(),
    )
    return SecurityChecker(policy)


def test_allowed_path_descendant_is_accepted() -> None:
    checker = _build_checker(allowed_paths=["/tmp"])
    resolved = checker.validate_path_access("/tmp/example.txt", "access")
    assert resolved.startswith("/tmp/")


def test_prefix_bypass_not_allowed() -> None:
    checker = _build_checker(allowed_paths=["/tmp"])
    with pytest.raises(SecurityViolation):
        checker.validate_path_access("/tmp_evil/example.txt", "access")


def test_forbidden_prefix_false_positive_is_blocked() -> None:
    checker = _build_checker(allowed_paths=[], forbidden_paths=["/etc"])
    resolved = checker.validate_path_access("/etc2/hosts", "access")
    assert resolved.startswith("/etc2/")


def test_forbidden_path_is_blocked() -> None:
    checker = _build_checker(allowed_paths=[], forbidden_paths=["/etc"])
    with pytest.raises(SecurityViolation):
        checker.validate_path_access("/etc/passwd", "access")
