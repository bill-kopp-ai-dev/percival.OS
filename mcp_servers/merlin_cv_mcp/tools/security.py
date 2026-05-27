from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict

from server import mcp
from utils.contracts import success_response
from utils.security_utils import get_security_metrics_snapshot

logger = logging.getLogger("percival-opencv-mcp.tools.security")

@mcp.tool("cv_get_security_metrics")
async def get_security_metrics() -> Dict[str, Any]:
    """
    Returns real-time security metrics for the OpenCV MCP server.
    """
    metrics = get_security_metrics_snapshot()
    data = {
        "security_metrics": metrics,
        "captured_events": int(sum(metrics.values())),
        "updated_at_utc": datetime.now(tz=timezone.utc).isoformat(),
    }
    return success_response(data, tool_name="cv_get_security_metrics")
