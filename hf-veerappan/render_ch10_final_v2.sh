#!/bin/bash
# CH10 final comps (2026-12-20, PC): build each shot's page once its graded plate is ready, render it, copy it to the
# film's Graphics folder. Logs: kidnap/renders/logs/final_v2_<shot>.log (not in the synced folder).
H=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan
PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
CLI=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
L=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/kidnap/renders/logs
GV="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates/Graded v2"
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH10 final v2"
FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe
mkdir -p "$OUT"; export PYTHONIOENCODING=utf-8 HYPERFRAMES_TELEMETRY_DISABLED=1
shot() {  # shot, needed alive file (or -)
  if [ "$2" != "-" ]; then until [ -f "$GV/$2" ] && grep -q "$2" "$L/chain_v3_alive.out" 2>/dev/null; do sleep 30; done; fi
  [ -f "$OUT/CH10_$1_final_v2.mp4" ] && { echo "have $1"; return; }
  t=$(date +%s)
  $PY -I $H/build_ch10_final_v2.py $1 > "$L/final_v2_$1.log" 2>&1
  (cd $H/ch10-final/$1 && node $CLI render -o renders/CH10_$1_final_v2.mp4 --fps 24 --crf 14 --browser-gpu --workers 1 >> "$L/final_v2_$1.log" 2>&1)
  cp $H/ch10-final/$1/renders/CH10_$1_final_v2.mp4 "$OUT/" && echo "$1 $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$1 FAILED (see final_v2_$1.log)"
}
shot S10 -; shot S12 -; shot S14 -
shot S06 K03_drift_day_alive_v3.mp4; shot S07 K03_drift_day_alive_v3.mp4
shot S13 K07_release_night_alive_v3.mp4
shot S01 K01_descent_night_alive_v3.mp4
shot S03 K02_walk_night_alive_v3.mp4; shot S04 K02_walk_night_alive_v3.mp4
shot S11a K06_forest_edge_golden_alive_v3.mp4; shot S11b K06_erode_night_alive_v3.mp4
# S11: the two halves joined by a 1 s dissolve (brief 4: "two closer shots joined by a dissolve")
if [ -f "$OUT/CH10_S11a_final_v2.mp4" ] && [ -f "$OUT/CH10_S11b_final_v2.mp4" ] && [ ! -f "$OUT/CH10_S11_final_v2.mp4" ]; then
  $FF -v error -y -i "$OUT/CH10_S11a_final_v2.mp4" -i "$OUT/CH10_S11b_final_v2.mp4" -filter_complex \
    "[0:v][1:v]xfade=transition=fade:duration=1:offset=9,format=yuv420p[v]" -map "[v]" -c:v libx264 -crf 14 -preset medium \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$OUT/CH10_S11_final_v2.mp4" && echo "S11 joined"
fi
echo FINAL_DONE > "$L/final_v2_done.txt"
