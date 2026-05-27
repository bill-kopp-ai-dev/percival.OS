from __future__ import annotations

from typing import Any

SERVER_NAME = "percival-opencv-mcp"
CONTRACT_VERSION = "2026-05-v1"

def build_nanobot_profile() -> dict[str, Any]:
    """
    Return a compact machine-readable profile for nanobot orchestration.
    """
    return {
        "server": SERVER_NAME,
        "contract_version": CONTRACT_VERSION,
        "response_contract": {
            "success": {"ok": True, "data": {}, "meta": {}},
            "error": {
                "ok": False,
                "error": "message",
                "code": "error_code",
                "details": {},
                "meta": {},
            },
        },
        "recommended_enabled_tools": [
            "cv_get_status",
            "cv_detect_objects",
            "cv_detect_faces",
            "cv_detect_features",
            "cv_resize_image",
            "cv_crop_image",
            "cv_apply_filter",
            "cv_get_security_metrics",
        ],
    }
