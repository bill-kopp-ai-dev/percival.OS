# 👁️ Percival OpenCV MCP
**High-performance local computer vision for percival.OS**

**Version 1.0.0**

[![Python](https://img.shields.io/badge/python-3.10+-yellow.svg)]()
[![MCP](https://img.shields.io/badge/mcp-server-blue.svg)]()
[![percival.OS](https://img.shields.io/badge/percival.OS-ecosystem-orange.svg)](https://github.com/bill-kopp-ai-dev/percival.OS)

## 📋 Description
**Percival OpenCV MCP** is a high-performance Model Context Protocol (MCP) server designed for local image and video manipulation. Built with **OpenCV**, it provides agentic capabilities for visual analysis, feature detection, and media processing while maintaining 100% data privacy within the **percival.OS** ecosystem.

This server enables agents to "see" and "manipulate" local media files using standardized, secure, and performant tools.

---

## 🛡️ percival.OS Principles
- **Privacy First**: All processing (including YOLO object detection) is performed locally. No data leaves your machine.
- **Data Sovereignty**: You maintain absolute control over your media files and detection models.
- **Hardened Security**: Sandbox path validation ensures the server only accesses authorized workspace directories.
- **Observability**: Standardized `cv_get_status` and `cv_get_security_metrics` for real-time monitoring.

---

## 🚀 Features & Tools
All tools use the `cv_` prefix for consistency within the Percival ecosystem.

### Image Analysis & Detection
- `cv_detect_objects`: Identify and locate objects (YOLOv3).
- `cv_detect_faces`: Locate human faces using Haar Cascades.
- `cv_detect_features`: Find keypoints using SIFT/ORB.
- `cv_get_image_stats`: Technical statistics (histogram, mean, stddev).

### Image Manipulation
- `cv_save_image`: Save, rename, or duplicate images.
- `cv_resize_image`: Scale images (prevent "Payload Too Large" errors).
- `cv_crop_image`: Extract specific rectangular regions.
- `cv_convert_color_space`: Convert between BGR, RGB, Gray, HSV, etc.
- `cv_apply_filter`: Blur, Gaussian, Median, and Bilateral filters.
- `cv_detect_edges`: Canny, Sobel, Laplacian edge detection.
- `cv_apply_threshold`: Convert to Black & White (Binary/Adaptive).
- `cv_detect_contours`: Find and draw shape outlines.
- `cv_find_shapes`: Detect geometric shapes (circles).
- `cv_match_template`: Locate sub-images within a larger image.

### Video Processing
- `cv_extract_video_frames`: Convert video segments to individual frames.
- `cv_detect_motion`: Identify movement between frames.
- `cv_combine_frames_to_video`: Reassemble images into video files.

### Observability
- `cv_get_status`: Health check, OpenCV version, and hardware stats.
- `cv_get_security_metrics`: Real-time security telemetry.

---

## ⚙️ Configuration in percival.OS (Nanobot)
Add the following configuration to your `~/.nanobot/config.json`:

```json
{
  "tools": {
    "mcpServers": {
      "percival-opencv": {
        "command": "uv",
        "args": [
          "run",
          "--directory",
          "/home/bill-kopp/Documents/percival.OS/percival.OS_Dev/mcp_servers/merlin_cv_mcp",
          "python",
          "main.py"
        ],
        "env": {
          "PYTHONUNBUFFERED": "1",
          "NANOBOT_WORKSPACE": "~/.nanobot/workspace",
          "OPENCV_DNN_MODELS_DIR": "/home/bill-kopp/Documents/percival.OS/percival.OS_Dev/mcp_servers/merlin_cv_mcp/models",
          "OPENCV_MCP_MAX_IMAGE_DIMENSION": "4096"
        }
      }
    }
  }
}
```

---

## 🛠️ Installation & Usage

```bash
# Clone the repository
cd mcp_servers/merlin_cv_mcp

# Sync environment
uv sync

# Run the server (stdio)
uv run percival-opencv-mcp

# Check server profile
uv run python3 main.py --print-profile
```

---

## 📚 About the Project
This server is part of the **percival.OS** project.

- **Main Repository**: [https://github.com/bill-kopp-ai-dev/percival.OS](https://github.com/bill-kopp-ai-dev/percival.OS)
- **License**: MIT

---
*Developed with ❤️ by the percival.OS Team*
