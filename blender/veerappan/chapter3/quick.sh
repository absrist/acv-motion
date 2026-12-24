#!/bin/bash
# a quick still while my own long render waits: quick.sh <samples> <res> <tag> <build> [frames]
cd "$(dirname "$0")"; L=$(pgrep -f "Blender -b -y" | head -1); [ -n "$L" ] && kill -STOP $L; trap '[ -n "$L" ] && kill -CONT $L' EXIT
FB1_RES=$2 blender -b --factory-startup --python build_ch03_$4.py -- "$PWD/ch03_$4$3.blend" "$PWD/stills/$4_still$3.png" $1 ${5:-start,end} > logs/$4_still$3.log 2>&1; echo "$4 exit $?"; grep -E "RENDERED|loose|on the hills|Error|Traceback|line " logs/$4_still$3.log | tail -14
