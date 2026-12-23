#!/bin/bash
# S08 camera and tent: frames 1-190 cleaned from the colour only (no grain in the blur), 150-384 the normal way (keeps cloth and ground), soft blend 150-190 while the focus moves. Then the queue goes on (encode, S13).
cd "$(dirname "$0")"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Chapter II v1"; F="$O/CH02_S08_camera-tent_v1_frames"; A="$O/_CH02_S08_passes"; L=logs/long.log; mkdir -p "$A"
for i in "$F"/f_*.png; do [ -f "$i" ] && [ ! -f "$A/done" ] && mv -n "$i" "$A/b_${i##*f_}"; done; export TMAX=12 GPU_DN=1 VOL_BIASED=0
r() { DN_RGB=$4 caffeinate -i blender -b -y "$PWD/ch02_s08_camera-tent_v2.blend" --python ../flashback/render_frames_mac.py -- "$A/$1_" $2 $3 64 100 >> $L 2>&1; }
r a 1 190 1; r b 150 384 0
[ "$(ls "$A" | grep -c '^a_')" = 190 ] && for f in $(seq 150 384); do [ -f "$A/$(printf b_%04d $f).png" ] || { echo "FAILED S08 b $f" >> $L; exit 1; }; done || { echo "FAILED S08 a" >> $L; exit 1; }
for f in $(seq 1 384); do n=$(printf %04d $f); if [ $f -le 150 ]; then cp -n "$A/a_$n.png" "$F/f_$n.png"; elif [ $f -ge 190 ]; then cp -n "$A/b_$n.png" "$F/f_$n.png"; else
  w=$(awk -v f=$f 'BEGIN{x=(f-150)/40; print x*x*(3-2*x)}'); ffmpeg -v error -n -i "$A/a_$n.png" -i "$A/b_$n.png" -filter_complex "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]blend=all_expr='A*(1-$w)+B*$w',format=rgba" "$F/f_$n.png"; fi; done
touch "$A/done"; exec bash queue_long_23dec.sh
