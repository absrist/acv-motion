#!/bin/bash
# run.sh A|B : the small moving previews of the 7 other places (640x360), and the light layers of the shooting; goes through guard.sh (stops when FL Studio or an edit app opens; finished pictures are skipped)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; M=$S/am/mv
few(){ mkdir -p $S/am/pv/M_$1; bash $S/pv/guard.sh $M/$1_few.txt "$B" -b $M/$1.blend -y --python $S/am/few.py -- $S/am/pv/M_$1/f_ "$2"; echo "$(date +%T) $1: $(ls $S/am/pv/M_$1 | wc -l) pictures"; }
if [ "$1" = A ]; then bash $S/pv/guard.sh $S/am/ff/layers.txt "$B" -b $V/renders/CH12_S08_police-fire_v2.blend -y --python $V/chapter12/flash_police_layers_v2.py -- $V/renders/CH12_S08_flash-layers_v2 96; echo "$(date +%T) layers: $(ls $V/renders/CH12_S08_flash-layers_v2 | wc -l)"; few TORCH "1-300/3,301-345/2,347-456/3"; few GROUP "1-528/3"; fi
if [ "$1" = B ]; then few CROP "1-1056/4"; few GUEST "1-261/3,262-262,265-528/4"; few OUT "1-432/3"; few CAMERA "1-240/3"; fi
echo "$(date +%T) chain $1 done"
