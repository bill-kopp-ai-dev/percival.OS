from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

def env_bool(var_name: str, default: bool = False) -> bool:
    val = os.getenv(var_name, "").lower().strip()
    if val in ("true", "1", "yes", "on"):
        return True
    if val in ("false", "0", "no", "off"):
        return False
    return default

def env_int(var_name: str, default: int, minimum: Optional[int] = None) -> int:
    try:
        val = int(os.getenv(var_name, str(default)))
        if minimum is not None:
            return max(minimum, val)
        return val
    except (ValueError, TypeError):
        return default

def env_float(var_name: str, default: float, minimum: Optional[float] = None) -> float:
    try:
        val = float(os.getenv(var_name, str(default)))
        if minimum is not None:
            return max(minimum, val)
        return val
    except (ValueError, TypeError):
        return default

# Paths & Workspace
NANOBOT_WORKSPACE = os.getenv("NANOBOT_WORKSPACE", "~/.nanobot/workspace")
SHARED_WORKSPACE_BASE = Path(os.getenv("OPENCV_MCP_WORKSPACE", "." if os.getenv("NANOBOT_WORKSPACE") else "./workspace")).resolve()

# We allow multiple roots by default
ALLOWED_ROOTS = [
    Path.home().resolve(),
    Path(os.getcwd()).resolve(),
    Path(NANOBOT_WORKSPACE).expanduser().resolve()
]

# Limits & Constraints
MAX_IMAGE_DIMENSION = env_int("OPENCV_MCP_MAX_IMAGE_DIMENSION", 4096, minimum=64)
MAX_VIDEO_FRAMES = env_int("OPENCV_MCP_MAX_VIDEO_FRAMES", 1200, minimum=1)
MAX_CAMERA_DURATION_SECONDS = env_int("OPENCV_MCP_MAX_CAMERA_DURATION_SECONDS", 60, minimum=1)
MAX_VIDEO_FPS = env_float("OPENCV_MCP_MAX_VIDEO_FPS", 60.0, minimum=1.0)

# Models
MODELS_DIR_ENV = os.getenv("OPENCV_DNN_MODELS_DIR")
DEFAULT_MODELS_DIR = (Path(__file__).resolve().parent.parent / "models").resolve()

def get_models_dir() -> Path:
    if MODELS_DIR_ENV:
        return Path(MODELS_DIR_ENV).expanduser().resolve()
    return DEFAULT_MODELS_DIR

# Security
STRICT_PATH_VALIDATION = env_bool("OPENCV_MCP_STRICT_PATH_VALIDATION", True)
