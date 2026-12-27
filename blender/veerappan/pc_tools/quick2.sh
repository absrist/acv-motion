# quick2.sh BLEND PREFIX SAMPLES W H "f,f" "f,f" ... : each group of frames in its own Blender, side by side
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; b=$1; p=$2; s=$3; w=$4; h=$5; shift 5
for g in "$@"; do "$B" -b "$b" -y --python $S/am/quick.py -- "$p" $s $w $h $g < /dev/null > "$p$g.txt" 2>&1 & done; wait
