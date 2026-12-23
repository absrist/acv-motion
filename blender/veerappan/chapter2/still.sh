#!/bin/bash
# still.sh <scene, e.g. s01_telephone> <version> [WxH] [samples] [frames]: build the scene and render test stills
cd "$(dirname "$0")"; s=$1; v=$2; R=${3:-960x540}; n=${4:-64}; f=${5:-start,end}
FB1_RES=$R caffeinate -i blender -b --factory-startup --python build_ch02_${s}_${v}.py -- "$PWD/ch02_${s}_${v}.blend" "$PWD/stills/${s}_${v}_$R.png" $n $f > logs/${s}_${v}.log 2>&1
grep -E "^\[|Error|error|Traceback|line [0-9]+" logs/${s}_${v}.log | tail -25
