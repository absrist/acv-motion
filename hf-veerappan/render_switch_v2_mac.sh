#!/bin/bash
# the 4 counters of build_switch_counter_v2.py. NOT while a Blender render runs. A finished file is never made again.
cd "$(dirname "$0")/switch-ov"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/Flashback switch/Flashback 2 to 7"
C=$(for d in ~/.npm/_npx/*/node_modules/hyperframes; do grep -q '"version": "0.10.33"' "$d/package.json" && echo "$d/bin/hyperframes.mjs"; done | head -1)
for n in SWITCH_FB3_back_counter_v2 SWITCH_FB5_back_counter_v2 SWITCH_FB7_in_counter_v2 SWITCH_FB7_back_counter_v2; do o="$O/$n.mov"; [ -f "$o" ] || (cd $n && caffeinate -i node "$C" render -o "$o" --fps 24 --browser-gpu --workers 3 --format mov </dev/null > ../$n.log 2>&1); echo "$n $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$o" 2>&1) frames"; done
