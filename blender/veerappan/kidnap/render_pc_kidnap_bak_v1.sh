#!/bin/bash
# PC lane for the Veerappan kidnap-route plates (2026-12-19). The user's split: the Mac renders about 70 % of every
# plate (from frame 1 forwards), the PC 30 % (from the last frame backwards) on its GPU (user's OK for tonight).
# render_plate.py "pc" mode stops at the PC's share while the Mac's pusher heartbeat is fresh; if the Mac is idle
# it carries on, so every plate gets done. Frames land on S: (the Mac's are copied there by push_frames_kidnap.py).
# A plate is rendered only when its .blend matches its line in plates/SHA256SUMS.txt; a plate being rebuilt has no
# line there, so the lane waits for it (night plates rebuilt with street lamps, 2026-12-19 00:50).
#   bash render_pc_kidnap.sh [plate ...]        default: K03 (day) first, then the two night plates
HERE="$(cd "$(dirname "$0")" && pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
FILM="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
mkdir -p "$HERE/renders/logs"; LOG="$HERE/renders/logs/render_pc_kidnap.log"   # renders/ is not synced: a log in the synced folder blocked the motion sync (2026-12-19)
PLATES="${*:-K03_drift_day K01_descent_night K02_walk_night}"
ready() {
  local want have
  want=$(tr -d '\r' < "$HERE/plates/SHA256SUMS.txt" | grep "[ *]$1.blend$" | cut -d' ' -f1)
  [ -n "$want" ] || return 1
  have=$(sha256sum "$HERE/plates/$1.blend" | cut -d' ' -f1)
  [ "$want" = "$have" ]
}
for p in $PLATES; do
  until ready "$p"; do echo "$(date '+%d %b %H:%M:%S') waiting for $p (being rebuilt)" >> "$LOG"; sleep 120; done
  out="$FILM/${p}_v1/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') PC lane $p" >> "$LOG"
  "$B" -b "$HERE/plates/$p.blend" --python "$HERE/render_plate.py" -- "$out" pc 48 2>&1 | grep --line-buffered "^FRAME\|LANE\|PC share\|Error\|Traceback" >> "$LOG"
  echo "$(date '+%d %b %H:%M:%S') blender done $p" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') PC LANE DONE" >> "$LOG"
