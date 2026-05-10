from percival_ubuntu_mcp.server import (
    SecureUbuntuController,
    UbuntuController,
    create_safe_policy,
    create_secure_policy,
)


def test_safe_policy_alias_matches_secure_policy() -> None:
    safe = create_safe_policy()
    secure = create_secure_policy()
    assert safe.allowed_paths == secure.allowed_paths
    assert safe.forbidden_paths == secure.forbidden_paths
    assert safe.max_command_timeout == secure.max_command_timeout


def test_ubuntu_controller_alias_points_to_secure_controller() -> None:
    assert UbuntuController is SecureUbuntuController
