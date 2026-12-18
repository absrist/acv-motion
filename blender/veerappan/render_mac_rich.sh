#!/bin/bash
# Mac lane for the Veerappan CH01 rich day renders (2026-12-19). Scene: blender-local/veerappan/rich/veer_rich_day_v1.blend
# (built by build_rich_day.py, exposure 1.3, user approved 03:05). The Mac goes from frame 1 forwards; the PC from the
# last frame backwards (.claim on S:). CPU denoise (VEER_CPU_DENOISE=1): Metal GPU denoise corrupts this scene's frames.
# push_frames_rich.py copies frames to S: and marks the PC's (.pc). Logs in renders/logs (not synced).
# Usage: bash render_mac_rich.sh SHOT:FOLDER [SHOT:FOLDER ...]   e.g. CH01_S04_gorge_golden:CH01_S04_gorge_rich_v1
HERE="$(cd "$(dirname "$0")" && pwd)"
BLEND="${RICH_BLEND:-$HOME/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/rich/veer_rich_day_v1.blend}"   # S02/S03: RICH_BLEND=..._wide.blend (forest ring, build_rich_apron.py)
FILM="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender"
LOG="$HERE/renders/logs/render_mac_rich.log"; mkdir -p "$HERE/renders/logs"
for job in "$@"; do
  shot=${job%%:*}; folder=${job##*:}
  out="$FILM/$folder/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') render $shot -> $folder" >> "$LOG"
  VEER_CPU_DENOISE=1 VEER_REVERSE=0 /Applications/Blender.app/Contents/MacOS/Blender -b "$BLEND" \
     --python "$HERE/shots.py" -- "$shot" "$out" 48 100 all >> "$HERE/renders/logs/blender_mac_rich.log" 2>&1
  echo "$(date '+%d %b %H:%M:%S') blender exit $? $shot" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') MAC RICH LANE DONE" >> "$LOG"
