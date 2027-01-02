#!/bin/bash
# mk2.sh SHORT ... : scene files of the moving scenes that are built inside finished scenes (answers_2jan_v1.py), no picture
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export MOVE=1
run(){ n=$1; base=$2; nice -n 10 "$B" -b "$base" -y --python $V/figures/answers_2jan_v1.py -- $S/mv/b/$n.blend - 8 100 < /dev/null > $S/mv/log/$n.txt 2>&1; echo "$n exit $? $(grep -c 'Error' $S/mv/log/$n.txt) errors $(grep -c '^SAVED' $S/mv/log/$n.txt) saved $(ls -la $S/mv/b/$n.blend 2>/dev/null | awk '{print $5}')"; }
tmp(){ VIEW=$2 N=$3 nice -n 10 "$B" -b $V/renders/final/ENDING_S13_temple-flame_v2.blend -y --python $V/chapter6/temple_flowers_v3.py -- $S/mv/b/$1.blend < /dev/null > $S/mv/log/$1.txt 2>&1; echo "$1 exit $? $(grep -c Error $S/mv/log/$1.txt) errors $(grep -c ^SAVED $S/mv/log/$1.txt) saved"; }
esc(){ VIEW=$2 N=288 nice -n 10 "$B" -b $V/renders/CH05_S08_lantern_v4.blend -y --python $V/chapter5/escape_v1.py -- $S/mv/b/$1.blend - 8 100 < /dev/null > $S/mv/log/$1.txt 2>&1; echo "$1 exit $? $(grep -c Error $S/mv/log/$1.txt) errors $(grep -c ^SAVED $S/mv/log/$1.txt) saved"; }
for k in "$@"; do case $k in
 CH11_S03b) SHOT=BOAT N=384 run $k $V/renders/final/CH11_S03_light-crosses-the-river_v2.blend;;
 CH11_S10b) SHOT=MIRROR N=432 run $k $V/renders/final/CH11_S10_room-in-the-mirror_v2.blend;;
 CH10_S04b) SHOT=RIVER N=384 run $k $V/renders/final/CH10_S04_river-1989_v1.blend;;
 CH02_S08b) SHOT=TENT N=384 run $k $V/renders/final/CH02_S08_tent-in-white_v3.blend;;
 CH06_S10) SHOT=HERO LAMPE=7 MOST=14 N=384 run $k $V/renders/CH05_S08_lantern_v4.blend;;
 CH06_S08) SHOT=TAKEN N=288 run $k $V/renders/CH05_S18_track_v1.blend;;
 ENDING_S03b) SHOT=QUEUE N=384 run $k $V/renders/final/ENDING_S03_rope-at-the-gate_v1.blend;;
 CH05_S08b) esc $k UP;;
 CH05_S08c) esc $k AWAY;;
 CH07_S04b) Q="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/scenes"; N=288 RAKE=.40 EXP=.32 nice -n 10 "$B" -b "$Q/CH07_S04_gift_v5.blend" -y --python $V/chapter7/medal_goddess_v1.py -- $S/medal/height.png $S/mv/b/$k.blend - 90 100 < /dev/null > $S/mv/log/$k.txt 2>&1; echo "$k exit $? $(grep -c 'Error' $S/mv/log/$k.txt) errors $(grep -c '^SAVED' $S/mv/log/$k.txt) saved";;
 ENDING_S13a) tmp $k DAY 288;;
 ENDING_S13b) tmp $k EVE 744;;
 esac & done; wait
