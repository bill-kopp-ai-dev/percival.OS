from mcp.server.fastmcp import FastMCP
import cv2
import sys
import os
from utils.nanobot_profile import SERVER_NAME

mcp = FastMCP(SERVER_NAME)

@mcp.tool("cv_get_status")
async def get_status() -> dict:
    """
    Returns the current status of the OpenCV MCP server.
    """
    from utils.security_utils import get_security_metrics_snapshot
    from utils.config import MAX_IMAGE_DIMENSION, ALLOWED_ROOTS
    
    return {
        "status": "operational",
        "opencv_version": cv2.__version__,
        "python_version": sys.version,
        "platform": sys.platform,
        "config": {
            "max_image_dimension": MAX_IMAGE_DIMENSION,
            "allowed_roots_count": len(ALLOWED_ROOTS)
        },
        "security": get_security_metrics_snapshot()
    }
