# t.sh SHOT BASE.blend f,f,... COLS : build 1 of the moving shots, small stills, 1 sheet
V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; S0=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; M0=$S0/am/mv
SHOT=$1 "$B" -b $V/renders/$2 -y --python $V/figures/move_people_v1.py -- $M0/$1.blend $M0/$1.png 14 480 270 $3 < /dev/null > $M0/$1.txt 2>&1
L0=""; for f in ${3//,/ }; do L0="$L0 $M0/$1_$f.png"; done; $PY -I $S0/am/grid.py $M0/$1_sheet.png $4 640 $L0; echo "== $1 $(date +%T)"; grep -hE "Traceback|Error|line [0-9]+,|stops at|glare" $M0/$1.txt | grep -v HIP | cut -c1-170 | head -16
