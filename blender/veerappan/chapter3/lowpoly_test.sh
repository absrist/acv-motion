#!/bin/bash
# the low-poly round (24 Dec): lowpoly_test.sh <samples> <res> <tag> <build> [frames]   one Blender at a time
cd "$(dirname "$0")"; while pgrep -qf "[Bb]lender -b"; do sleep 1; done
FB1_RES=$2 caffeinate -i blender -b --factory-startup --python build_ch03_$4.py -- "$PWD/ch03_$4$3.blend" "$PWD/stills/$4_still$3.png" $1 ${5:-start,end} > logs/$4_still$3.log 2>&1; echo "$4 exit $?"; grep -E "RENDERED|Error|Traceback|line " logs/$4_still$3.log | tail -8
