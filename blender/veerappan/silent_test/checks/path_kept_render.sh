#!/bin/bash
# scenes that were made longer or shorter: 9 small pictures each, to compare with the approved preview (is the whole camera path still there?)
cd C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pathtest
Q="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/scenes"
while read c n f; do [ -e ../pv/STOP_PC ] && break; mkdir -p $c; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$Q/$n.blend" -y --python ../am/few.py -- $PWD/$c/f_ "1-$f/$(( (f - 1) / 8 ))" < /dev/null | grep "few\]\|Error"; done <<'L'
ridge9 CH09_S06_ridge_v4 690
razor CH07_S05_razor_v4 576
answers CH07_S09_ground-for-4-answers_v4 1200
lampout CH10_S21_lamp-out_v2 276
mic12 CH12_S10_microphone_v1 684
sunrise CH12_G_road-before-sunrise_v3 336
player16 CH12_S16_player_v3 336
L
