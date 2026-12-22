#!/bin/bash
# Mac wrapper for render_layers_v3.py (python with numpy + cv2 through uv; keeps the Mac awake). Same arguments.
cd "$(dirname "$0")"
exec caffeinate -i uv run --quiet --with numpy --with pillow --with scipy --with opencv-python-headless python -I render_layers_v3.py "$@"
