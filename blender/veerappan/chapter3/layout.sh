#!/bin/bash
# quick layout pictures, no Cycles: layout.sh <script-stem> <still-stem> [ENV=..]
cd "$(dirname "$0")"; s=$1; n=$2; shift 2
env CH3_LAYOUT=1 "$@" nice -n 15 /usr/bin/env blender -b --factory-startup --python build_ch03_${s}.py -- "$PWD/ch03_${n}.blend" "$PWD/stills/${n}.png" 16 > logs/${n}_layout.log 2>&1
grep -E "^\[|Error|Traceback|^  File .*build_ch03|ch03_common" logs/${n}_layout.log | tail -9
