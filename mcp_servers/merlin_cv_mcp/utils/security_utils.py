from __future__ import annotations

import logging
import threading
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict

logger = logging.getLogger("percival-opencv-mcp.security")

_COUNTERS_LOCK = threading.Lock()
_SECURITY_COUNTERS: Counter[str] = Counter()

def _sanitize_detail_value(value: Any) -> Any:
    if isinstance(value, (bool, int, float)) or value is None:
        return value
    text = str(value).replace("\r", " ").replace("\n", " ").strip()
    if len(text) > 200:
        text = f"{text[:200]}..."
    return text

def record_security_event(event: str, **details: Any) -> None:
    event_name = str(event).strip() or "unknown_security_event"
    with _COUNTERS_LOCK:
        _SECURITY_COUNTERS[event_name] += 1

    if details:
        safe_details = {k: _sanitize_detail_value(v) for k, v in details.items()}
        logger.warning("Security event: %s | details=%s", event_name, safe_details)
    else:
        logger.warning("Security event: %s", event_name)

def get_security_metrics_snapshot() -> Dict[str, int]:
    with _COUNTERS_LOCK:
        return dict(_SECURITY_COUNTERS)
