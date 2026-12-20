#!/bin/bash
# Veerappan CH10 S09a-d, the 108-day calendar (2026-12-20, PC): full graphics, 8 s each.
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH10 final v2/Full graphics"; mkdir -p "$OUT"
for p in "a the-first-trips" "b the-deal-dies" "c nagappa-escapes" "d govindaraj-freed"; do set -- $p
  n="CH10_S09$1_calendar-$2_v2"; [ -f "$OUT/$n.mp4" ] && { echo "have $n"; continue; }
  t=$(date +%s); npx remotion render VEER-CH10-S09$1-Calendar "out/$n.mp4" --crf 16 --log=error && cp "out/$n.mp4" "$OUT/" && echo "$n $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$n FAILED"
done
