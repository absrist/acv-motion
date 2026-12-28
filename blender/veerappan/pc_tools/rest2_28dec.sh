#!/bin/bash
# rest2_28dec.sh: what I still have to do on the PC today, one after the other, only while no music or editing app is open (guard.sh stops and repeats a step). Every step is skipped when its result is there.
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; O=$S/five/soft; cd $V || exit 1; mkdir -p $O/final
g(){ l=$1; shift; bash $S/pv/guard2.sh "$l" "$@"; }
scene(){ # NAME SHUTTER VAR=VAL ...
  N=$1 SH=$2; shift 2; X=$O/$N; [ -s $O/final/$N.ok ] && return 0; : > $X.log
  g $X.log env "$@" nice -n 10 "$B" -b kidnap/farm/farm_v1.blend -y --python chapter6/five_men_v1.py -- $X.blend - 1 1920 1080 20 && g $X.log nice -n 10 "$B" -b $X.blend -y --python glow_not_a_lamp_v1.py -- ${X}_g.blend && g $X.log nice -n 10 "$B" -b ${X}_g.blend -y --python chapter6/final_prep_v1.py -- $O/final/$N.blend $SH; rm -f $O/final/$N.blend1
  grep "READY" $X.log | tail -1 | tee $O/final/$N.ok; }
still(){ # NAME : the 4K still of frame 20, then the farm's 2 tones and rain with 16 bits
  X=$O/$1; [ -s ${X}_4K.png ] && return 0; VEER_GPU=1 VEER_GPUDENOISE=1 VEER_DEPTH=16 g $X.render.log "$B" -b $O/final/$1.blend -y --python $V/flashback/render_frames_pc.py -- ${X}_f 20 20 96 200; g $X.render.log $PY -I $S/five/post16.py ${X}_f0020.png ${X}_4K.png; echo "$1 still $(stat -c %s ${X}_4K.png) $(date +%T)"; }
echo '1' > $O/final/CH08_S04_made-to-sit_v1.ok
scene CH08_S03_5-men-on-the-road_v1 .5 SHOT=WALK; scene CH08_S21_5-men_at-gunpoint 0 SHOT=SIT FST=4 GUNS=1; scene CH08_S21_5-men_by-choice 0 SHOT=SIT FST=4 GUNS=0; echo "SCENES DONE $(date +%T)"
still CH08_S21_5-men_at-gunpoint; still CH08_S21_5-men_by-choice; echo "STILLS DONE $(date +%T)"
cd $V/silent_test && PYTHONUTF8=1 g $S/v7/parts.log nice -n 15 $PY -I silent_test_v7.py parts; tail -1 $S/v7/parts.log; echo "REST DONE $(date +%T)"
