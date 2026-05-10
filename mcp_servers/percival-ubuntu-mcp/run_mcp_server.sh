#!/usr/bin/env bash
set -euo pipefail

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
SHARED_PYTHON="$WORKSPACE_ROOT/.venv/bin/python"

if [ -x "$SHARED_PYTHON" ] && \
  PYTHONPATH="$SCRIPT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" \
  "$SHARED_PYTHON" -c "import percival_ubuntu_mcp, mcp" >/dev/null 2>&1; then
  PYTHONPATH="$SCRIPT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" exec "$SHARED_PYTHON" -m percival_ubuntu_mcp "$@"
fi

PYTHONPATH="$SCRIPT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m percival_ubuntu_mcp "$@"
