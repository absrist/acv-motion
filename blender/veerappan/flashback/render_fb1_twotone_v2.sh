#!/bin/bash
# FB1 S06 + S07 in the ambulance road colours (2026-12-20 19:00 rule), 4K finals, PC GPU
cd "$(dirname "$0")"
BL="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
O="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Flashback 1 v2"
export FB1_RES=3840x2160
"$BL" -b --factory-startup --python build_fb1_scenes.py -- sandal fb1_sandal_v2.blend "$O/FB1_S06_sandalwood_hideout_4k_twotone_v2.png" 128 > logs/final_sandal_v2.log 2>&1
"$BL" -b --factory-startup --python build_fb1_scenes.py -- tusks fb1_tusks_v2.blend "$O/FB1_S07_tusks_4k_twotone_v2.png" 128 > logs/final_tusks_v2.log 2>&1
grep -h RENDERED logs/final_sandal_v2.log logs/final_tusks_v2.log
