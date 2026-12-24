#!/bin/bash
# the low-poly long renders of Chapter III, one after the other, after everything that is already rendering. Safe to run again: finished frames are skipped.
# S13 court v5: the user's yes to the low-poly court (24 Dec, "Yes, that's it", through the PC at 20:18). 160 samples, as the still.
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter III v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; LOG="$PWD/logs/long.log"; RF=../flashback/render_frames_mac.py
SHOTS="${*:-CH03_S13_court_v2:384:ch03_s13_court_v5}"
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
while pgrep -qf "queue_ch03_v2.sh" || pgrep -qf "[Bb]lender -b"; do sleep 3; done
for s in $SHOTS; do IFS=: read -r n last bl <<< "$s"; F="$O/${n}_frames"; [ -f "$O/$n.mp4" ] && continue; mkdir -p "$F"; say "START $n"
  caffeinate -i blender -b -y "$bl.blend" --python $RF -- "$F/f_" 1 "$last" 160 100 >> logs/blender_long.log 2>&1; c=$(ls "$F" | grep -c '^f_.*png$'); say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] || { say "STOPPED $n"; exit 1; }
  ffmpeg -v error -n -framerate 24 -i "$F/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$n.mp4" && say "ENCODED $n"; done
