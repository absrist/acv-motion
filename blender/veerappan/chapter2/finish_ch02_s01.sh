#!/bin/bash
# telephone: waits for the render, then the clip (1-384) and the 40 s hold (385-404 looped)
cd "$(dirname "$0")"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Chapter II v1"; F="$O/CH02_S01_telephone_v1_frames"; L=logs/s01_finish.log
while pgrep -qf "render_frames_mac.py -- $F/f_"; do sleep 2; done
n=$(ls "$F" | grep -c '^f_.*png$'); echo "$(date '+%T') frames $n/404" >> $L; [ "$n" -eq 404 ] || { echo "STOPPED, frames missing" >> $L; exit 1; }
ffmpeg -v error -n -framerate 24 -i "$F/f_%04d.png" -frames:v 384 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/CH02_S01_telephone_v1.mp4" >> $L 2>&1
bash hold_push.sh "$F/f_" 385 20 40 1.06 1200 650 "$O/CH02_S01_telephone_hold_v1.mp4" >> $L 2>&1; echo "$(date '+%T') encoded, exit $?" >> $L
