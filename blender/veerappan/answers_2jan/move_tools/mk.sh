#!/bin/bash
# mk.sh NAME ... : builds the scene files of the new moving scenes (no picture), into S/mv/b/NAME.blend
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p $S/mv/b $S/mv/log; export MOVE=1 FB1_RES=1920x1080
run(){ n=$1; shift; nice -n 10 "$B" -b --factory-startup -y --python "$@" -- $S/mv/b/$n.blend "" 96 1 < /dev/null > $S/mv/log/$n.txt 2>&1; echo "$n exit $? $(grep -c 'Error' $S/mv/log/$n.txt) errors $(ls -la $S/mv/b/$n.blend 2>/dev/null | awk '{print $5}')"; }
for k in "$@"; do case $k in
 CH03_S11) (cd $V/chapter3; VIEW=HEAR EXP=.80 FB1_FRAMES=480 run $k hearing_v1.py);;
 CH03_S11b) (cd $V/chapter3; VIEW=FILES EXP=.80 FB1_FRAMES=456 run $k hearing_v1.py);;
 CH03_S12) (cd $V/chapter3; VIEW=ONE FB1_FRAMES=384 run $k hearing_v1.py);;
 CH03_S13) (cd $V/chapter3; FB1_FRAMES=384 run $k sandals_v1.py);;
 CH03_S14) (cd $V/chapter3; VIEW=DAY FB1_FRAMES=600 run $k cell_v1.py);;
 CH06_S35) (cd $V/chapter3; VIEW=NIGHT FILL=12 EXP=1.25 FB1_FRAMES=384 run $k cell_v1.py);;
 CH09_S06c) (cd $V/chapter12; VIEW=LEAVES FB1_FRAMES=288 run $k shells_v1.py);;
 CH12_S11b) (cd $V/chapter12; VIEW=ROAD FB1_FRAMES=288 run $k shells_v1.py);;
 CH04_S05b) (cd $V/chapter4; VIEW=DRIVE FB1_FRAMES=384 run $k meenyam_ambush_v1.py);;
 CH04_S05c) (cd $V/chapter4; VIEW=BEND FB1_FRAMES=384 run $k meenyam_ambush_v1.py);;
 CH04_S06b) (cd $V/chapter4; VIEW=FIGHT CAMP="103.5 -7.5 101.75 111 0 2.6 28" FB1_FRAMES=384 run $k meenyam_ambush_v1.py);;
 CH04_S06c) (cd $V/chapter4; VIEW=AFTER FB1_FRAMES=384 run $k meenyam_ambush_v1.py);;
 esac & done; wait
