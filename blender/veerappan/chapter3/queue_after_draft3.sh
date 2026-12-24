#!/bin/bash
# small jobs for after queue_ch03_draft3.sh: Chapter V's calendar that stops on 28 September (6 s).
cd "$(dirname "$0")/../../../acv-remotion"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH05 v1/Full graphics"; mkdir -p "$O"
while ps -axo command | grep -q "^[^ ]*Blender -b\|^bash queue_ch03_v[2345]\|^bash queue_ch03_draft"; do sleep 20; done
o="$O/CH05_S02b_calendar-28-september_v1.mp4"; [ -f "$o" ] || caffeinate -i npx --no-install remotion render src/index.ts VEER-CH05-S02b-Calendar "$o" --codec=h264 --crf=14 --color-space=bt709 > ../blender/veerappan/chapter3/logs/ch05_calendar.log 2>&1
echo "CH05 calendar $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$o") frames"
