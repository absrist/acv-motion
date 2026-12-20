#!/bin/bash
# Veerappan CH10 S05 / S15 locator v2 (2026-12-20, PC): full graphics, 15 s each.
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH10 final v2/Full graphics"; mkdir -p "$OUT"
for p in "S05-Locator-v2 CH10_S05_locator-night-drive_v2" "S15-Heli-v2 CH10_S15_locator-helicopters_v2"; do set -- $p
  t=$(date +%s); npx remotion render VEER-CH10-$1 "out/$2.mp4" --crf 16 --log=error && cp "out/$2.mp4" "$OUT/" && echo "$2 $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$2 FAILED"
done
