#!/bin/bash
# waits for the samples test, then 2 stills of the van (lights on, lights out), then the 4 flashback counters
cd "$(dirname "$0")"; while pgrep -f "^bash samples_test.sh" >/dev/null; do sleep 5; done
for l in 1 0; do VAN_LIGHTS=$l FB1_RES=1920x1080 caffeinate -i blender -b --factory-startup --python build_ch12_s07_van-far_v1.py -- "$PWD/ch12_s07_van-far_v1_lights$l.blend" "$PWD/logs/van_v1_lights$l.png" 96 1 > logs/van_lights$l.log 2>&1; done
echo "STILLS $(ls logs/van_v1_lights*.png)"; bash ../../../hf-veerappan/render_switch_v2_mac.sh; echo "COUNTERS done"
