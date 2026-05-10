# S4.3 Rollout Guide (Phase 4 + Phase 5)

This guide operationalizes secure rollout for the hardened Ubuntu MCP server.

## Scope

- Continuous security gates in CI (tests, security checks, secret scanning).
- Canary-first rollout with explicit rollback criteria.

## Phase 4: Continuous Assurance

Use these checks as required merge gates:

1. `uv run --dev python -m pytest -q`
2. `uv run python -m percival_ubuntu_mcp --security-test`
3. `uv run python scripts/secret_scan.py`
4. `timeout 8s uv run python -m percival_ubuntu_mcp --policy secure` (must stay alive until timeout)

## Phase 5: Safe Rollout

Run preflight + canary smoke locally:

```bash
./scripts/rollout_canary.sh
```

Preflight only:

```bash
./scripts/rollout_canary.sh --preflight-only
```

### Canary Window (48h)

1. Keep conservative `enabledTools` in production config.
2. Monitor:
   - `get_server_status()` -> `error_rate`, per-tool failures, uptime stability.
   - Audit log for bursts of `SECURITY_VIOLATION`.
   - User-facing workflow success in nanobot.

### Rollback Criteria

Rollback if any of the following occurs:

1. Sustained `error_rate > 0.05`.
2. Repeated false-positive command blocks on trusted operations.
3. Unexpected rise in security violations correlated with legitimate traffic.

### Rollback Procedure

1. Restore previous `mcpServers.percival-ubuntu` config block.
2. Restart nanobot runtime (`agent`/`gateway`).
3. Preserve audit logs for postmortem.

