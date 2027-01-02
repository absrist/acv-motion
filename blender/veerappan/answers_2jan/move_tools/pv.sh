#!/bin/bash
# pv.sh NAME FRAMES STEP PERCENT SAMPLES [blend] : small moving preview (CPU, or the card with GPU=1), then a clip and a sheet: S/mv/p/NAME/, S/mv/NAME.mp4, S/mv/NAME.jpg
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
n=$1; f=$2; st=$3; pc=$4; sm=$5; b=${6:-$S/mv/b/$n.blend}; mkdir -p $S/mv/p/$n; rm -f $S/mv/p/$n/f_*.png; export VEER_GPU=${GPU:-0} VEER_BLUR=${BLUR:-.5} VEER_NOISE=.1 VEER_GPUDENOISE=${GPU:-0}
t=$(date +%s); nice -n 10 "$B" -b "$b" -y --python $V/flashback/render_frames_pc.py -- $S/mv/p/$n/f_ 1 $f $sm $pc $st < /dev/null > $S/mv/log/pv_$n.txt 2>&1; echo "$n: $(ls $S/mv/p/$n | grep -c png) pictures, $(( $(date +%s) - t )) s"
nice -n 10 $PY -I $S/mv/clip.py $S/mv/p/$n $st $S/mv/$n.mp4 $S/mv/$n.jpg
