#!/bin/bash
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; R=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/final; Q="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/scenes"
for n in "$@"; do [ -e $S/pv/STOP_PC ] && { echo STOPPED; exit; }; ls $S/full2/o/${n}_0*.jpg >/dev/null 2>&1 && continue; f=$R/$n.blend; [ -e "$f" ] || f="$Q/$n.blend"; [ -e "$f" ] || { echo "NO FILE $n"; continue; }
  "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$f" -y --python $S/full2/look.py -- $S/full2/o/$n < /dev/null 2>&1 | grep "^LOOK\|Error"; done; echo "$(date +%T) ALL LOOKED"
