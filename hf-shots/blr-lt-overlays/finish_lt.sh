#!/usr/bin/env bash
# Finish Living Terrain shots as their plates arrive (PC lanes in lpcity/out, the Mac's in lpcity/from_mac):
# builds the overlay, renders it and copies it to the film folder. Stops when every shot is done or after 10 hours.
cd "$(dirname "$0")"; export PATH="$PATH:/c/Users/ACV/Documents/ACV-CLAUDE-Tools/bin"
OUT="/s/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics/Living Terrain v1"
for i in $(seq 1 300); do
  python -I make_overlay.py --all --render 2>&1 | grep -v "^no plate yet\|render:" 
  n=$(python -I -c "import json;a=json.load(open('../../blender/bengaluru/stages/lpshots.json'));b=json.load(open('../../blender/bengaluru/stages/plinths.json'));print(len([k for k in list(a)+list(b) if not k.startswith('_')]))")
  have=$(ls "$OUT" | grep -c "_LT_${LT_OUT:-v3}.mp4")
  echo "$(date +%T) finished $have of $n"
  [ "$have" -ge "$n" ] && break
  sleep 120
done
