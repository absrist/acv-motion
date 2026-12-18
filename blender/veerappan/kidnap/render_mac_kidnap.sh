#!/bin/bash
# Mac lane for the Veerappan kidnap-route plates (2026-12-19; user: "ask MAC to take 70% of the load as it can do a
# bit faster"). The Mac renders every plate from frame 1 forwards (Metal); the PC goes from the last frame
# backwards and stops at its 30 % while the Mac is working. push_frames_kidnap.py copies the Mac's frames to the
# PC's S: folder, marks the frames the PC already has (.pc) so they're skipped, and keeps a heartbeat file there.
# The .blend files live OUTSIDE the synced motion folder: ~/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/kidnap/
HERE="$(cd "$(dirname "$0")" && pwd)"
BL="$HOME/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/kidnap"
FILM="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
LOG="$HERE/render_mac_kidnap.log"
for p in K01_descent_night K02_walk_night K03_drift_day; do
  out="$FILM/${p}_v1/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') render $p" >> "$LOG"
  /Applications/Blender.app/Contents/MacOS/Blender -b "$BL/$p.blend" --python "$HERE/render_plate.py" -- "$out" all 48 >> "$HERE/blender_mac_kidnap.log" 2>&1
  echo "$(date '+%d %b %H:%M:%S') blender exit $? $p" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') MAC LANE DONE" >> "$LOG"
