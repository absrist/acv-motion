#!/bin/bash
# the 18:51 round: S13 v3, S03 v5 (S14 v2 and S08 v2 as before), one after another. $@ = which (s13 s14 s08 s03)
cd "$(dirname "$0")"; export FB1_RES=1920x1080; SM=${SMP:-160}
r(){ blender -b --factory-startup --python build_ch03_$1.py -- "$PWD/ch03_$1.blend" "$PWD/stills/$1_still.png" $SM $2 > logs/$1_still.log 2>&1; echo "$1 exit $?"; grep -E "RENDERED|Error|Traceback|stone" logs/$1_still.log; }
for s in "$@"; do case $s in s13) r s13_court_v3 start,end;; s14) r s14_bench_v2 140;; s08) r s08_jail-wall_v2 1;; s03) r s03_forest-road_v5 start,120,end;; esac; done
