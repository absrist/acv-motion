#!/bin/bash
# fq.sh FILE:frame ... : chosen frames of packed scenes in renders/final at final quality (96 samples, motion blur) into S/fq/<FILE>_<frame>.png; waits for the dance test, 1 at a time
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; mkdir -p $S/fq
while [ "$(ls $S/dance/mv2 | grep -c png)" -lt "${WAITFOR:-126}" ]; do [ -f $S/pv/STOP_PC ] && exit; sleep 5; done
for x in "$@"; do n=${x%%:*}; f=${x##*:}; [ -f $S/pv/STOP_PC ] && break; o=$S/fq/$(printf "%s_%04d" $n $f).png; [ -f $o ] && continue
  FR=$f OUTP=$S/fq/${n}_ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b $V/renders/final/$n.blend -y --python $S/pv/fq.py < /dev/null 2>&1 | grep "\[fq\]\|Error" | grep -v HIP; done; echo "FQ DONE"
