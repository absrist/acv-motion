#!/bin/bash
# layout build + light picture of 1 scene: look.sh <script-stem> <still-stem> <frame> [ENV=..]
cd "$(dirname "$0")"; s=$1; n=$2; f=$3; shift 3; ./layout.sh $s $n "$@" | grep -E "Error|File|LAYOUT" | cut -c1-90
nice -n 15 blender -b ch03_$n.blend --python light_blend.py -- "$PWD/stills/${n}_light.png" $f > logs/${n}_light.log 2>&1; grep -E "LIGHT|Error" logs/${n}_light.log | grep -o "Error.*\|[0-9.]* s Ag.*"
