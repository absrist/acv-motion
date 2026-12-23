#!/bin/bash
# the 4 full-size hut stills, one after another
cd "$(dirname "$0")"
for j in "outside 24 start" "outside 360 end" "inside 20 day" "inside 150 night"; do set -- $j
FB1_RES=1920x1080 blender -b --factory-startup --python build_ch02_hut_v1.py -- $1 "$PWD/ch02_hut_$1_v1.blend" "$PWD/stills/hut_$1_v1_$3.png" 160 $2 > logs/hut_$1_$3.log 2>&1; done
