#!/bin/bash
# the PC's 17:50 fixes: S03 (3 frames), S06 (1 frame), one after another
cd "$(dirname "$0")"; export FB1_RES=1920x1080 A=1
r() { blender -b --factory-startup --python build_ch03_$1.py -- "$PWD/ch03_$1.blend" "$PWD/stills/$1_still.png" ${3:-160} $2 > logs/$1_still.log 2>&1; echo "$1 exit $?"; grep -E "Error|Traceback|RENDERED|metres|stones" logs/$1_still.log; }
for j in "$@"; do case $j in s03) r s03_forest-road_v3 start,120,end;; s06) r s06_mmhills_v3 230,384;; esac; done; ls -la stills | grep _v3
