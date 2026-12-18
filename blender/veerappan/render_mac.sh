#!/bin/bash
# Mac lane for the Veerappan Blender shots (2026-12-18). The .blend lives OUTSIDE the synced motion folder
# (~/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/) because the motion sync deleted it twice.
# S02: from the end backwards (the PC did 1-78 forwards). S05: from the start forwards (the PC's CPU "pcshare" lane goes backwards).
# push_frames.py copies finished frames to the PC's S: folder and marks the PC's frames (.pc) so they are skipped.
HERE="$(cd "$(dirname "$0")" && pwd)"
BLEND="$HOME/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/veer_clay_forest_v1.blend"
FILM="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
LOG="$HERE/render_mac.log"
for job in CH01_S04_gorge_golden:1 CH01_S03_zoom_gopinatham:1 CH01_S02_forest_push:1 CH01_S05_gopinatham_night:0; do
  shot=${job%%:*}; rev=${job##*:}
  out="$FILM/${shot}_v1/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') render $shot reverse=$rev" >> "$LOG"
  VEER_REVERSE=$rev /Applications/Blender.app/Contents/MacOS/Blender -b "$BLEND" \
     --python "$HERE/shots.py" -- "$shot" "$out" 48 100 all >> "$HERE/blender_mac.log" 2>&1
  echo "$(date '+%d %b %H:%M:%S') blender exit $? $shot" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') MAC LANE DONE" >> "$LOG"
