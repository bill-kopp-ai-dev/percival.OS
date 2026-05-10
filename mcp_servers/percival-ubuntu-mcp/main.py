#!/usr/bin/env python3
"""Legacy compatibility wrapper.

Prefer running the packaged module:
- python -m percival_ubuntu_mcp
"""

from __future__ import annotations

from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from percival_ubuntu_mcp.server import *  # noqa: F401,F403
from percival_ubuntu_mcp.__main__ import run


if __name__ == "__main__":
    run()
