# strip7.sh BLEND NAME COLS f,f,... : small stills (480x270) of these moments on 1 sheet
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
"$B" -b "$1" -y --python $S/am/quick.py -- $S/am/m7/$2 14 480 270 $4 < /dev/null > $S/am/m7/$2.txt 2>&1; L=""; for f in ${4//,/ }; do L="$L $S/am/m7/$2_$f.png"; done; $PY -I $S/am/grid.py $S/am/m7/$2_sheet.png $3 640 $L; grep -hE "Traceback|Error:" $S/am/m7/$2.txt | grep -v HIP | head -3
