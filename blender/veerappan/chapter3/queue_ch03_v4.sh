#!/bin/bash
# tonight's long renders after the court: S09 door, S14 bench, S02 verandah, in the PC's order (24 Dec, 21:06). The user's yes: "Yes, render them". Safe to run again: finished frames are skipped; a scene that fails twice is left and the next one starts.
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter III v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; LOG="$PWD/logs/long.log"; RF=../flashback/render_frames_mac.py
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
until [ -f "$O/CH03_S13_court_v2.mp4" ] && ! ps -axo command | grep -q "^[^ ]*Blender -b\|^bash queue_ch03_v3"; do sleep 5; done
for s in CH03_S09_door_v2:384:ch03_s09_door_v3 CH03_S14_bench_v2:384:ch03_s14_bench_v4 CH03_S02_verandah_v2:384:ch03_s02_verandah_v5; do IFS=: read -r n last bl <<< "$s"; F="$O/${n}_frames"; [ -f "$O/$n.mp4" ] && continue; mkdir -p "$F"; say "START $n"
  for t in 1 2; do caffeinate -i blender -b -y "$bl.blend" --python $RF -- "$F/f_" 1 "$last" 160 100 >> logs/blender_long.log 2>&1; c=$(ls "$F" | grep -c '^f_.*png$'); [ "$c" -eq "$last" ] && break; done
  say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] || { say "FAILED $n, going on"; continue; }
  ffmpeg -v error -n -framerate 24 -i "$F/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$n.mp4" </dev/null && say "ENCODED $n"; done
