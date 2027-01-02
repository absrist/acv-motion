#!/bin/bash
# rain_pc.sh <in.png> <out.png> <pitch> <lens> [extra flags]: falling rain by day, with the PC's post_finish.py (no night grade)
set -e; D="C:/Users/ACV/AppData/Local/Temp/mac_night"; n=$(basename "$1"); ssh acv-pc "New-Item -ItemType Directory -Force '$D' | Out-Null" </dev/null
scp -q "$1" "acv-pc:$D/$n"; ssh acv-pc "D:/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe -I C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/post_finish.py $D/$n $D/out_$n --rain $3 $4 --bloom 0.2 --vig 0.25 ${@:5}" </dev/null; scp -q "acv-pc:$D/out_$n" "$2"
