#!/usr/bin/env bash
# Living Terrain moving shots: render a list of shots one after another (2026-12-19).
#   bash render_lpshots.sh <lane name> <shot id> [<shot id> ...]
# Works on the Mac (Metal) and the PC (Git Bash). Frames: lpcity/frames/<shot>/f_####.png (resumes: frames on disk
# are skipped). When a shot is complete it is encoded with the Living Terrain grade to lpcity/out/<shot>_plate_v1.mp4
# (+ _track.json beside it, for the HyperFrames labels). On the Mac it is then copied to the PC (from_mac/).
# Log: lpcity/logs/<lane>.log (logs/, frames/ and out/ are not synced by the motion repo).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
LANE="$1"; shift
mkdir -p lpcity/logs lpcity/out
LOG="lpcity/logs/$LANE.log"
if [ "$(uname)" = "Darwin" ]; then
  BL="/Applications/Blender.app/Contents/MacOS/Blender"; MAC=1
else
  BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; MAC=0
fi
GRADE="eq=contrast=1.12:saturation=1.30:gamma=0.97,curves=all='0/0 0.25/0.22 0.75/0.78 1/1',format=yuv420p"
for SHOT in "$@"; do
  VIEW=$(python3 -c "import json;print(json.load(open('lpshots.json'))['$SHOT']['view'])" 2>/dev/null || python -c "import json;print(json.load(open('lpshots.json'))['$SHOT']['view'])")
  NF=$(python3 -c "import json;print(json.load(open('lpshots.json'))['$SHOT']['frames'])" 2>/dev/null || python -c "import json;print(json.load(open('lpshots.json'))['$SHOT']['frames'])")
  echo "$(date '+%F %T') START $SHOT ($VIEW, $NF frames)" >> "$LOG"
  t0=$(date +%s)
  BLR_SHOT="$SHOT" BLR_ENGINE=EEVEE BLR_EXP="${BLR_EXP:--0.55}" "$BL" -b --factory-startup --python build_lpcity.py -- "$VIEW" lpcity/out/_unused.png "${BLR_SAMPLES:-24}" 100 >> "$LOG" 2>&1
  n=$(ls lpcity/frames/$SHOT/f_*.png 2>/dev/null | wc -l | tr -d ' ')
  # a placeholder (0-byte file) means another process is still on that frame
  z=$(find lpcity/frames/$SHOT -name 'f_*.png' -size 0 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date '+%F %T') RENDERED $SHOT: $n frames ($z empty) in $(( $(date +%s) - t0 )) s" >> "$LOG"
  if [ "$n" -ge "$NF" ] && [ "$z" -eq 0 ]; then
    ffmpeg -loglevel error -y -framerate 24 -i "lpcity/frames/$SHOT/f_%04d.png" -vf "$GRADE" -c:v libx264 -crf 14 -preset slow -tune grain "lpcity/out/${SHOT}_plate_v1.mp4"
    cp "lpcity/frames/$SHOT/_track.json" "lpcity/out/${SHOT}_track.json"
    echo "$(date '+%F %T') ENCODED lpcity/out/${SHOT}_plate_v1.mp4" >> "$LOG"
    if [ "$MAC" = "1" ]; then
      scp -q "lpcity/out/${SHOT}_plate_v1.mp4" "lpcity/out/${SHOT}_track.json" \
        "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/lpcity/from_mac/" \
        && echo "$(date '+%F %T') COPIED to the PC: $SHOT" >> "$LOG" || echo "$(date '+%F %T') COPY FAILED: $SHOT" >> "$LOG"
    fi
  fi
done
echo "$(date '+%F %T') LANE $LANE DONE" >> "$LOG"
