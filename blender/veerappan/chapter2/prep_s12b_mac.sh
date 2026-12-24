#!/bin/bash
# bonfire second angle, prepare only (no long render): waits for the queue, bakes S12 v3's flames at 128, then S12b's blend and frames 1 and 350
cd "$(dirname "$0")"; L=logs/s12b.log; D="$PWD/s12_mac"; mkdir -p "$D"; say(){ echo "$(date '+%F %T') $*" >> $L; }
while pgrep -qf "bash queue_long_23dec.sh" || pgrep -qf "ender -b"; do sleep 5; done
say BAKE; FIRE_RES=128 FIRE_CACHE="$D/fire_cache" blender -b --factory-startup --python build_ch02_s12_campfire_v3.py -- "$D/s12_bonfire_v3.blend" > logs/s12b_bake.log 2>&1; grep "flames baked\|Error" logs/s12b_bake.log >> $L
grep -q "flames baked" logs/s12b_bake.log || { say "FAILED bake"; exit 1; }
say STILLS; blender -b --factory-startup -y "$D/s12_bonfire_v3.blend" --python build_ch02_s12b_second-angle_v1.py -- "$D/ch02_s12b_v1.blend" "$D/s12b.png" 100 64 1,350 > logs/s12b_still.log 2>&1; grep "TIME\|SAVED\|Error" logs/s12b_still.log >> $L
[ -s "$D/s12b_350.png" ] && say "READY" || say "FAILED stills"
