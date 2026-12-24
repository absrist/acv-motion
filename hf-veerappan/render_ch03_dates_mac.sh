#!/bin/bash
# Chapter III's last date layers (build_ch03_dates_v1.py) and its 4 calendars (VeerCalendar.tsx). NOT while a Blender render runs. A finished file is never made again.
cd "$(dirname "$0")/ch03-pages"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH03 v1"; mkdir -p "$O/Overlays" "$O/Calendars"
C=$(for d in ~/.npm/_npx/*/node_modules/hyperframes; do grep -q '"version": "0.10.33"' "$d/package.json" && echo "$d/bin/hyperframes.mjs"; done | head -1)
ok() { f=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$2" 2>/dev/null); [ "$f" = "$3" ] && echo "OK $1 $f" || echo "BAD $1: $f frames, wanted $3"; }
L() { o="$O/Overlays/CH03_$2_v1.mov"; [ -f "$o" ] && { echo "there $o"; return; }; (cd "$1" && caffeinate -i node "$C" render -o "$o" --fps 24 --browser-gpu --workers 3 --format mov </dev/null >"../$1.log" 2>&1); ok "$1" "$o" $3; }
K() { o="$O/Calendars/CH03_$1_calendar-$2_v1.mp4"; [ -f "$o" ] && { echo "there $o"; return; }; (cd ../../acv-remotion && caffeinate -i npx --no-install remotion render "VEER-CH03-$1-Calendar" "$o" --crf 14 --color-space=bt709 </dev/null >"../hf-veerappan/ch03-pages/$1-calendar.log" 2>&1); ok "$1" "$o" $3; }
L S08-years S08_years 672; L CH10S06-29aug S15b_29-august 192; L SW2-counter SW2_counter-2001-2000 96
K S11 3-august 288; K S11b 3-to-5-august 144; K S11c 19-and-28-august 240; K S11d 29-august 192
