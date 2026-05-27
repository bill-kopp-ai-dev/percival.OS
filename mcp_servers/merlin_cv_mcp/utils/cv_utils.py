from __future__ import annotations

import cv2
import os
from pathlib import Path
from typing import Optional, Any
from datetime import datetime, timezone

def save_and_display(image, original_path: str, suffix: str) -> str:
    """
    Saves the processed image and returns the new path.
    """
    p = Path(original_path)
    # Create a new filename: original_name_suffix.ext
    new_name = f"{p.stem}_{suffix}{p.suffix}"
    new_path = p.parent / new_name
    
    cv2.imwrite(str(new_path), image)
    return str(new_path)

def get_image_info(image) -> dict:
    """
    Returns basic metadata about an OpenCV image.
    """
    h, w = image.shape[:2]
    c = image.shape[2] if len(image.shape) > 2 else 1
    return {
        "width": w,
        "height": h,
        "channels": c,
        "dtype": str(image.dtype)
    }

def validate_int_param(name: str, value: Any, minimum: Optional[int] = None, maximum: Optional[int] = None) -> int:
    """
    Validates an integer parameter.
    """
    try:
        v = int(value)
        if minimum is not None and v < minimum:
            raise ValueError(f"Parameter '{name}' must be at least {minimum}")
        if maximum is not None and v > maximum:
            raise ValueError(f"Parameter '{name}' must be no more than {maximum}")
        return v
    except (TypeError, ValueError) as e:
        raise ValueError(f"Invalid value for parameter '{name}': {e}")

def get_timestamp() -> str:
    """
    Returns a compact UTC timestamp for filenames.
    """
    return datetime.now(tz=timezone.utc).strftime("%Y%m%d_%H%M%S")

def validate_float_param(name: str, value: Any, minimum: Optional[float] = None, maximum: Optional[float] = None) -> float:
    """
    Validates a float parameter.
    """
    try:
        v = float(value)
        if minimum is not None and v < minimum:
            raise ValueError(f"Parameter '{name}' must be at least {minimum}")
        if maximum is not None and v > maximum:
            raise ValueError(f"Parameter '{name}' must be no more than {maximum}")
        return v
    except (TypeError, ValueError) as e:
        raise ValueError(f"Invalid value for parameter '{name}': {e}")
