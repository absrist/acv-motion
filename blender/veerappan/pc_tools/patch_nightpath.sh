#!/bin/bash
# Night path v9 (VII S01): the men in pictures 1 to 350 drawn again without the black patches, then set into the finished pictures. Start it beside queue_pc_v2.sh; safe to start again.
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
N=CH07_S01_path-at-night_v9; R=$V/renders; FR=$R/${N}_frames; PC=$R/${N}_pieces; NEW=$R/${N}_patched; OLD=$R/${N}_frames_before-folds; C="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/claims/$N/done.txt"
[ -e $OLD/DONE ] && { echo "already patched: $(cat $OLD/DONE)"; exit 0; }
export VEER_BLUR=.5 VEER_NOISE=.05 VEER_STOP=$S/pv/STOP_PC
"$B" -b $R/final/$N.blend -y --python $V/figures/patch_people_v1.py -- $PC 1 350 < /dev/null > $R/logs/pieces_CH07_S01_v9.log 2>&1
n=$(ls $PC | grep "^p_.*png$" | grep -vc tmp); [ "$n" -eq 350 ] || { echo "only $n of 350 pieces, stopped: start me again"; exit 1; }
$PY -I $V/figures/patch_people_paste_v1.py $FR $PC $NEW 1 350 || exit 1
[ "$(ls $NEW | grep -c '^f_.*png$')" -eq 350 ] || { echo "not 350 patched pictures"; exit 1; }
mkdir -p $OLD; for i in $(seq -f %04g 1 350); do cp -n $FR/f_$i.png $OLD/f_$i.png && mv -f $NEW/f_$i.png $FR/f_$i.png || { echo "stopped at $i"; exit 1; }; done; date > $OLD/DONE; echo "350 pictures patched, the old ones are in $OLD"
if [ "$(ls $FR | grep -c '^f_.*png$')" -ge 528 ]; then for k in $(seq 1 60); do [ -e "$C" ] && break; sleep 10; done; bash $S/st/fin.sh $N 528 "CH07 v1"; bash $S/st/master.sh $N "CH07 v1"; echo "clip and master made again with the patched pictures"; fi
