#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

WORKSPACE_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
SHARED_PYTHON="$WORKSPACE_ROOT/.venv/bin/python"

echo "==> Running pytest suite"
if [ -x "$SHARED_PYTHON" ] && \
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" \
  "$SHARED_PYTHON" -c "import pytest" >/dev/null 2>&1; then
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" "$SHARED_PYTHON" -m pytest -q
elif python3 -c "import pytest" >/dev/null 2>&1; then
  python3 -m pytest -q
else
  echo "WARNING: pytest is not available in shared .venv or system python; skipping pytest suite."
fi

echo "==> Running built-in controller tests"
if [ -x "$SHARED_PYTHON" ] && \
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" \
  "$SHARED_PYTHON" -c "import percival_ubuntu_mcp, mcp" >/dev/null 2>&1; then
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" "$SHARED_PYTHON" -m percival_ubuntu_mcp --test
else
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" python3 -m percival_ubuntu_mcp --test
fi

echo "==> Running built-in security tests"
if [ -x "$SHARED_PYTHON" ] && \
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" \
  "$SHARED_PYTHON" -c "import percival_ubuntu_mcp, mcp" >/dev/null 2>&1; then
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" "$SHARED_PYTHON" -m percival_ubuntu_mcp --security-test
else
  PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}" python3 -m percival_ubuntu_mcp --security-test
fi

echo "==> All tests passed"
