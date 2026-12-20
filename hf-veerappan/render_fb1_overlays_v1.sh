#!/bin/bash
# Flashback 1 overlays (2026-12-20, PC): transparent ProRes 4444 MOVs for Premiere (plate V1, overlay V2, same start).
H=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan
CLI=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
L=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/flashback/logs
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/Flashback 1 v2/Overlays"
mkdir -p "$OUT" $L; export HYPERFRAMES_TELEMETRY_DISABLED=1
for n in "$@"; do
  t=$(date +%s)
  (cd $H/fb1-ov/$n && rm -f renders/*.mov && node $CLI render -o renders/$n.mov --format mov --fps 24 --browser-gpu --workers 4 > "$L/fb1_ov_$n.log" 2>&1)
  cp $H/fb1-ov/$n/renders/$n.mov "$OUT/" && echo "$n $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$n FAILED (see fb1_ov_$n.log)"
done
echo DONE
