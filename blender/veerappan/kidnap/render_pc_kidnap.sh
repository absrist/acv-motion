#!/bin/bash
# PC lane for the Veerappan kidnap-route plates (2026-12-19). The user's split: the Mac renders about 70 % of every
# plate (from frame 1 forwards), the PC 30 % (from the last frame backwards) on its GPU (user's OK for tonight).
# render_plate.py "pc" mode stops at the PC's share while the Mac's pusher heartbeat is fresh; if the Mac is idle
# it carries on, so every plate gets done. Frames land on S: (the Mac's are copied there by push_frames_kidnap.py).
HERE="$(cd "$(dirname "$0")" && pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
FILM="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
LOG="$HERE/render_pc_kidnap.log"
for p in K01_descent_night K02_walk_night K03_drift_day; do
  out="$FILM/${p}_v1/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') PC lane $p" >> "$LOG"
  "$B" -b "$HERE/plates/$p.blend" --python "$HERE/render_plate.py" -- "$out" pc 48 2>&1 | grep --line-buffered "^FRAME\|LANE\|PC share\|Error\|Traceback" >> "$LOG"
  echo "$(date '+%d %b %H:%M:%S') blender done $p" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') PC LANE DONE" >> "$LOG"
