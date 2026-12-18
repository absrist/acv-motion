#!/bin/bash
# v2 re-render on the Mac (2026-12-18): S02 (camera end tilted down, no model edge) and S05 (moon not mirrored, no lake flare).
HERE="$(cd "$(dirname "$0")" && pwd)"
BLEND="$HOME/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/veer_clay_forest_v1.blend"
FILM="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
for shot in CH01_S02_forest_push CH01_S05_gopinatham_night; do
  out="$FILM/${shot}_v2/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') render v2 $shot" >> "$HERE/render_mac.log"
  /Applications/Blender.app/Contents/MacOS/Blender -b "$BLEND" --python "$HERE/shots.py" -- "$shot" "$out" 48 100 all >> "$HERE/blender_mac.log" 2>&1
  ffmpeg -y -loglevel error -framerate 24 -i "$out/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -crf 14 -preset slow -tune grain -movflags +faststart "$FILM/${shot}_v2/${shot}_v2.mp4"
  echo "$(date '+%d %b %H:%M:%S') done v2 $shot ($(ls "$out" | grep -c 'png$') frames)" >> "$HERE/render_mac.log"
done
echo "$(date '+%d %b %H:%M:%S') V2 DONE" >> "$HERE/render_mac.log"
