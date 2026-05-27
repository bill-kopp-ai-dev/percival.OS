from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from .config import ALLOWED_ROOTS, STRICT_PATH_VALIDATION

def safe_path(path_str: str) -> Path:
    """
    Ensures the path is resolved and safe.
    """
    path = Path(path_str).expanduser().resolve()
    
    if STRICT_PATH_VALIDATION:
        # Check if it's within allowed roots
        is_safe = any(str(path).startswith(str(root)) for root in ALLOWED_ROOTS)
        if not is_safe:
            raise PermissionError(f"Access to path {path} is blocked (outside allowed roots).")
            
    return path

def validate_path(path_str: str, must_exist: bool = True) -> tuple[Path, Optional[str]]:
    """
    Validates and resolves a path, returning (Path, ErrorMessage).
    """
    try:
        path = safe_path(path_str)
        if must_exist and not path.exists():
            return path, f"Path does not exist: {path}"
        return path, None
    except Exception as e:
        return Path(path_str), str(e)
