#!/usr/bin/env bash
# REGION shots (KRS, Kaveri, pipeline): render a list of shots one after another (Mac, 2026-12-20).
#   bash render_region.sh <lane name> <shot id> [...]     (shots in regionshots.json, builder build_region.py, stage kaveri_wide)
# Frames: region/frames/<shot>_<v>/f_####.png (resumes). Plate: region/out/<shot>_plate_<v>.mp4 + <shot>_track_<v>.json,
# graded like the Living Terrain plates; on the Mac copied to the PC's lpcity/from_mac/. Log: region/logs/<lane>.log (not synced).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
LANE="$1"; shift
mkdir -p region/logs region/out; LOG="region/logs/$LANE.log"
if [ "$(uname)" = "Darwin" ]; then BL="/Applications/Blender.app/Contents/MacOS/Blender"; MAC=1; else BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; MAC=0; fi
GRADE="eq=contrast=1.12:saturation=1.30:gamma=0.97,curves=all='0/0 0.25/0.22 0.75/0.78 1/1',format=yuv420p"
V="${RG_VER:-v1}"; export BLR_FSUFFIX="_$V"
for SHOT in "$@"; do
  NF=$(python3 -c "import json;print(json.load(open('regionshots.json'))['$SHOT']['frames'])" 2>/dev/null || python -c "import json;print(json.load(open('regionshots.json'))['$SHOT']['frames'])")
  STG=$(python3 -c "import json;print(json.load(open('regionshots.json'))['$SHOT'].get('stage','kaveri_wide'))" 2>/dev/null || python -c "import json;print(json.load(open('regionshots.json'))['$SHOT'].get('stage','kaveri_wide'))")
  echo "$(date '+%F %T') START $SHOT ($NF frames, $V, stage $STG)" >> "$LOG"; t0=$(date +%s)
  BLR_SHOT="$SHOT" BLR_ENGINE=EEVEE BLR_EXP="${BLR_EXP:--0.55}" "$BL" -b --factory-startup --python build_region.py -- "$STG" region/out/_unused.png "${BLR_SAMPLES:-24}" 100 >> "$LOG" 2>&1
  D=region/frames/${SHOT}_$V
  n=$(ls $D/f_*.png 2>/dev/null | wc -l | tr -d ' '); z=$(find $D -name 'f_*.png' -size 0 2>/dev/null | wc -l | tr -d ' ')
  echo "$(date '+%F %T') RENDERED $SHOT: $n frames ($z empty) in $(( $(date +%s) - t0 )) s" >> "$LOG"
  if [ "$n" -ge "$NF" ] && [ "$z" -eq 0 ]; then
    ffmpeg -loglevel error -y -framerate 24 -i "$D/f_%04d.png" -vf "$GRADE" -c:v libx264 -crf 14 -preset slow -tune grain "region/out/${SHOT}_plate_$V.mp4"
    cp "$D/_track.json" "region/out/${SHOT}_track_$V.json"
    echo "$(date '+%F %T') ENCODED region/out/${SHOT}_plate_$V.mp4" >> "$LOG"
    if [ "$MAC" = "1" ]; then
      scp -q "region/out/${SHOT}_plate_$V.mp4" "region/out/${SHOT}_track_$V.json" \
        "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/lpcity/from_mac/" \
        && echo "$(date '+%F %T') COPIED to the PC: $SHOT" >> "$LOG" || echo "$(date '+%F %T') COPY FAILED: $SHOT" >> "$LOG"
    fi
  fi
done
echo "$(date '+%F %T') LANE $LANE DONE" >> "$LOG"
