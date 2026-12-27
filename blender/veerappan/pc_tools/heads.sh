#!/bin/bash
# heads.sh NAME ... : near heads of packed scenes in renders/final, cut out at full size -> S/heads
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; mkdir -p $S/heads
for n in "$@"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b $V/renders/final/$n.blend -y --python $V/figures/head_look_v1.py -- $S/heads/ 5 45 < /dev/null 2>&1 | grep "\[head\]\|Error\|Traceback" | grep -v HIP; done
