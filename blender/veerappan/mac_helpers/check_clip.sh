#!/bin/bash
# everything for looking at 1 finished clip, parts side by side: bash check_clip.sh NAME OUTFOLDER   -> NAME_9.png, _end.png, _b.jpg, _worst.png, next_first.png
H=$(cd "$(dirname "$0")"; pwd); F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; Q="$F/05 Videos/Blender/Queue VI to the Ending"; N=$1; O=$2
M=$(find "$F/05 Videos/Graphics" -name "$N.mp4" | head -1); [ -f "$M" ] || { echo "no clip $N"; exit 1; }; echo "$M"
T=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$M" | tr -d ',')
( bash "$H/clip_look.sh" "$M" "$O/$N" > "$O/$N.txt" 2>&1; cat "$O/$N.txt"
  w=$(grep -oE "worst [0-9.]+ % at [0-9]+" "$O/$N.txt" | head -1 | awk '{print $NF}'); [ -n "$w" ] && ffmpeg -v error -y -i "$M" -vf "select='between(n,$((w-2)),$((w)))',scale=1280:-1,tile=1x3" -fps_mode passthrough -frames:v 1 "$O/${N}_worst.png" ) &
( uv run --offline -q --with numpy python -I "$H/join.py" "$M" 1 $T ) &
( uv run --offline -q --with numpy python -I "$H/shift.py" "$M" 1 $T | tr -s ' ' '\n' | awk 'NR%16==1' | tr '\n' ' '; echo ) &
( i=0; n=$N; until [ $i -gt 75 ]; do n=$(grep " starts, " "$Q/state Mac/logs/loop.log" | tail -1 | awk '{print $2}'); [ "$n" != "$N" ] && [ -f "$Q/frames Mac/$n/f_0002.png" ] && break; sleep 1; i=$((i+1)); done
  [ "$n" != "$N" ] && [ -f "$Q/frames Mac/$n/f_0001.png" ] && sips -Z 1600 "$Q/frames Mac/$n/f_0001.png" --out "$O/next_first.png" >/dev/null && echo "next: $n" ) & wait
df -g ~ | awk 'NR==2{print $4" GB free"}'
