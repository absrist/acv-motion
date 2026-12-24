#!/bin/bash
# Chapter V's 2 pages (build_ch05_pages_v1.py). NOT while a Blender render runs. A finished file is never made again.
cd "$(dirname "$0")/ch05-pages"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH05 v1/Pages"; mkdir -p "$O"
C=$(for d in ~/.npm/_npx/*/node_modules/hyperframes; do grep -q '"version": "0.10.33"' "$d/package.json" && echo "$d/bin/hyperframes.mjs"; done | head -1)
for x in "S19-last-message S19_last-message_page 288" "S22-but-for-the-escape S22_but-for-the-escape_page 480"; do read -r p o n <<< "$x"; f="$O/CH05_${o}_v1.mp4"
  [ -f "$f" ] || (cd "$p" && caffeinate -i node "$C" render -o "$f" --fps 24 --browser-gpu --workers 3 --crf 14 </dev/null > "../$p.log" 2>&1); c=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$f"); [ "$c" = "$n" ] && echo "OK $p $c" || echo "BAD $p: $c, wanted $n"; done
