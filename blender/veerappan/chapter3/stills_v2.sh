#!/bin/bash
# the 7 first look stills, one after another (Cycles, 1920x1080, 1 frame each). Only when no other Blender renders. stills.sh [name ...]
cd "$(dirname "$0")"; export FB1_RES=1920x1080
one() { s=$1; n=$2; f=$3; shift 3; [ -n "$ONLY" ] && [[ " $ONLY " != *" ${n%%_*} "* ]] && return
  env "$@" blender -b --factory-startup --python build_ch03_${s}.py -- "$PWD/ch03_${n}.blend" "$PWD/stills/${n}_still.png" 160 $f > logs/${n}_still.log 2>&1; echo "$n exit $? $(ls -la stills/${n}_still*.png 2>/dev/null | awk '{print $5}' | tail -1)"; }
ONLY="$*"
# S06: first and last frame too; green still seen in the last one = all of S06 down to .25 (PC, 24 Dec 14:50)
# the PC's order (24 Dec): S02 S09 S03 S06 S08 S13 S14
one s02_verandah_v2 s02_verandah_v2 90 A=1; one s08-s09_jail_v2 s09_door_v2 150 SHOT=door; one s03_forest-road_v2 s03_forest-road_v2 120 A=1; one s03_forest-road_v3 s03_forest-road_v3 start,120,end A=1; one s06_mmhills_v2 s06_mmhills-first_v2 1 A=1; one s06_mmhills_v2 s06_mmhills-last_v2 384 A=1; one s06_mmhills_v2 s06_mmhills_v2 230 A=1
one s08-s09_jail_v2 s08_jail-wall_v2 1 SHOT=wall; one s13_court_v2 s13_court_v2 190 A=1; one s14_bench_v2 s14_bench_v2 140 A=1
