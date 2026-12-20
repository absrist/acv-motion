#!/bin/bash
# Cold-open overlays (2026-12-20, PC): transparent ProRes 4444 MOVs for Premiere, after the CH10 split renders.
H=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan
PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
CLI=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
L=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/kidnap/renders/logs
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/Cold open v1/Overlays"
mkdir -p "$OUT"; export PYTHONIOENCODING=utf-8 HYPERFRAMES_TELEMETRY_DISABLED=1
until [ -f $L/split_v2_done.txt ]; do sleep 15; done
$PY -I $H/build_coldopen_overlays_v1.py > $L/coldopen_ov_build.log 2>&1
for n in INTRO_S01_date_overlay_v1 INTRO_S02_farm_overlay_v1 INTRO_S07_day_counter_overlay_v1 INTRO_S07_road_overlay_v1; do
  [ -f "$OUT/$n.mov" ] && { echo "have $n"; continue; }
  t=$(date +%s)
  (cd $H/coldopen-ov/$n && rm -f renders/*.mov && node $CLI render -o renders/$n.mov --format mov --fps 24 --browser-gpu --workers 1 > "$L/coldopen_ov_$n.log" 2>&1)
  cp $H/coldopen-ov/$n/renders/$n.mov "$OUT/" && echo "$n $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$n FAILED (see coldopen_ov_$n.log)"
done
echo DONE > $L/coldopen_ov_done.txt
