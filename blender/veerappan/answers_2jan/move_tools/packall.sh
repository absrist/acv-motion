#!/bin/bash
# packall.sh "SHORT FINAL" ... : packed final scene files, 5 at a time
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
one(){ nice -n 10 "$B" -b $S/mv/b/$1.blend -y --python $V/chapter6/final_prep_v1.py -- $V/renders/final/$2.blend .5 < /dev/null 2>&1 | grep -E "^READY|Error" | cut -c1-260; }
i=0; for q in "$@"; do one $q & i=$((i+1)); [ $((i % 5)) = 0 ] && wait; done; wait
