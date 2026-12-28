#!/bin/bash
# A finished clip that queue_mac.sh stopped with "check failed" (planned black pictures or a flash): LOOK AT IT FIRST, then
#   bash pass_by_hand_mac.sh NAME "why it is fine"
# does what the loop would have done: clean master, mp4 to S:, done on the shared list, pictures to the PC.
n=$1; why=$2; [ -n "$why" ] || { echo "usage: pass_by_hand_mac.sh NAME why"; exit 1; }
F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; Q="05 Videos/Blender/Queue VI to the Ending"; ST="$F/$Q/state Mac"; C="$(cd "$(dirname "$0")" && pwd)"; X="$F/$Q/frames Mac/$n"; cd "$F" || exit 1
grep -q "^$n check" "$ST/failed.txt" || { echo "$n is not in failed.txt"; exit 1; }
read -r _ fr _ d < <(grep "^$n " "$ST/claims.txt"); [ -n "$d" ] || { fr=$3; d=$4; }; [ -n "$d" ] || { echo "not in claims.txt: add FRAMES FOLDER"; exit 1; }
[ "$(ls "$X" | grep -c '^f_[0-9]*\.png$')" = "$fr" ] || { echo "pictures missing"; exit 1; }
R="05 Videos/Masters 10-bit/${d//_/ }/$n.mov"; mkdir -p "$(dirname "$R")"
[ -f "$R" ] || { ffmpeg -v error -y -framerate 24 -i "$X/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p10le" -c:v prores_ks -profile:v 4444 -qscale:v 4 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$R.part.mov" </dev/null && mv "$R.part.mov" "$R"; }
[ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$R")" = "$fr" ] || { echo "master not complete"; exit 1; }
s=$(grep -oE '^FRAME [0-9]+ [0-9.]+s' "$ST/logs/$n.log" | awk '{v=$3; sub("s","",v); t+=v; c++} END{printf "%.1f", c ? t/c : 0}')
o=$(bash ~/Documents/ACV-CLAUDE-Tools/scripts/to_s.sh "05 Videos/Graphics/${d//_/ }/$n.mp4" </dev/null | head -1); case "$o" in ok*|have*) ;; *) echo "copy error: $o"; exit 1;; esac
ssh acv-pc "python -I C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/render_queue_v1.py done Mac $n $s" </dev/null | grep -q "^done" || { echo "the list did not answer"; exit 1; }
echo "$n $s $(date '+%d %b %H:%M')" >> "$ST/done.txt"; grep -v "^$n " "$ST/failed.txt" > "$ST/failed.new"; mv "$ST/failed.new" "$ST/failed.txt"
echo "$(date +%H:%M) clip $n on S:, $s s a frame (passed by hand: $why)" | tee -a "$ST/logs/loop.log"
grep -q "^$n " "$ST/tomove.txt" 2>/dev/null || echo "$n $fr $d" >> "$ST/tomove.txt"; bash "$C/move_frames_mac.sh" "$ST" "$F/$Q/frames Mac"
