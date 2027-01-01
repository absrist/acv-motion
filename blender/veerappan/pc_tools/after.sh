#!/bin/bash
# after.sh NAME "FOLDER" a b c d : waits until the PC's loop has finished NAME (clip + master on S:), then 6 pictures (look29/NAME_four.png), blink check (look29/blink_NAME.jpg), masters read whole and copied
export PYTHONUTF8=1; S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; N=$1; C="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/$2/$1.mp4"; shift 2
L=${LOG:-C:/Users/ACV/AppData/Local/Temp/claude/b25d33e7af735a72/a055b6da-3072-4bb1-a79d-49c156dfd29e/tasks/bw0b5n0x6.output}
until grep -q "master on S: $N\|$N: master is there" "$L"; do grep -q "QUEUE STOPS" "$L" && { sleep 60; grep -q "master on S: $N" "$L" || { echo "the loop has stopped without $N"; exit 1; }; }; sleep 10; done; date +%T; grep "$N" "$L" | tail -3
cd $S/look29 && $PY -I four.py "$C" $N 1 "$@" -1 | tail -1
(nice -n 10 $PY -u -I $V/pc_tools/blink_check.py $S/look29/blink_$N.jpg 1 "$C" | tail -3) & (nice -n 10 $PY -I $S/space/readnew.py | tail -1; python -I $S/space/secondcopy.py | tail -1) & wait; date +%T
