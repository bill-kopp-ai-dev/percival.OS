#!/usr/bin/env bash
set -euo pipefail

# S4.3 rollout helper:
# - Runs preflight quality gates
# - Boots server in canary mode for a short smoke window
# - Prints operator checklist for 48h observation and rollback

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PREFLIGHT_ONLY="false"
if [[ "${1:-}" == "--preflight-only" ]]; then
  PREFLIGHT_ONLY="true"
fi

echo "==> S4.3 preflight: sync deps"
UV_CACHE_DIR=/tmp/uv-cache uv sync --dev

echo "==> S4.3 gate: pytest"
UV_CACHE_DIR=/tmp/uv-cache uv run --dev python -m pytest -q

echo "==> S4.3 gate: security tests"
UV_CACHE_DIR=/tmp/uv-cache uv run python -m percival_ubuntu_mcp --security-test

echo "==> S4.3 gate: secret scan"
UV_CACHE_DIR=/tmp/uv-cache uv run python scripts/secret_scan.py

if [[ "$PREFLIGHT_ONLY" == "true" ]]; then
  echo "Preflight completed (--preflight-only)."
  exit 0
fi

AUDIT_FILE="/tmp/ubuntu_mcp_audit.canary.log"
rm -f "$AUDIT_FILE"

echo "==> Canary smoke: boot secure server for 8s (stdio mode)"
set +e
timeout 8s env \
  UBUNTU_MCP_RESPONSE_MODE=compact \
  UBUNTU_MCP_AUDIT_JSON=true \
  UBUNTU_MCP_AUDIT_REDACT_SENSITIVE=true \
  UBUNTU_MCP_AUDIT_MAX_FIELD_LENGTH=256 \
  UBUNTU_MCP_AUDIT_LOG_FILE="$AUDIT_FILE" \
  UV_CACHE_DIR=/tmp/uv-cache \
  uv run python -m percival_ubuntu_mcp --policy secure >/tmp/ubuntu_mcp_canary.out 2>/tmp/ubuntu_mcp_canary.err
STATUS=$?
set -e

if [[ "$STATUS" -ne 0 && "$STATUS" -ne 124 ]]; then
  echo "Canary smoke failed with exit=$STATUS"
  echo "--- stderr ---"
  sed -n '1,120p' /tmp/ubuntu_mcp_canary.err
  exit 1
fi

echo "==> Canary smoke passed (exit=$STATUS; 124 means timeout window elapsed)."
echo "--- stderr preview ---"
sed -n '1,80p' /tmp/ubuntu_mcp_canary.err

if [[ -f "$AUDIT_FILE" ]]; then
  echo "--- audit preview ---"
  sed -n '1,40p' "$AUDIT_FILE"
fi

cat <<'EOF'
Next operator steps (Phase 5):
1. Keep canary config active for 48h with reduced enabledTools.
2. Monitor:
   - get_server_status() error_rate and per-tool failures
   - audit log volume and SECURITY_VIOLATION spikes
   - nanobot task success rate for critical workflows
3. Rollback trigger examples:
   - sustained tool error_rate > 5%
   - repeated false-positive command blocks in trusted workflows
4. Fast rollback:
   - revert to previous config_ex.json mcpServers.percival-ubuntu block
   - restart nanobot/gateway
EOF
