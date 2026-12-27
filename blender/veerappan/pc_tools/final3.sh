S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd $S/am
( "$B" -b $V/renders/from_mac/blend/CH12_S05_drive-off_v3.blend -y --python $V/chapter12/build_ch12_s05_he-comes_v1.py -- $S/am/F_comes.blend $S/am/F_comes.png 64 1920 1080 < /dev/null > F_comes.txt 2>&1 ) &
( SHOT=FIRE FL=1,4:.6 "$B" -b road_c.blend -y --python $V/chapter12/build_ch12_s08_police-line_v1.py -- $S/am/F_fire.blend $S/am/F_fire.png 64 1920 1080 < /dev/null > F_fire.txt 2>&1 ) &
( SHOT=WAIT "$B" -b road_c.blend -y --python $V/chapter12/build_ch12_s08_police-line_v1.py -- $S/am/F_wait.blend $S/am/F_wait.png 64 1920 1080 < /dev/null > F_wait.txt 2>&1 ) &
wait; grep -h "RENDERED\|Error\|line [0-9]" F_comes.txt F_fire.txt F_wait.txt | grep -v HIP | cut -c1-160; date +%H:%M:%S
