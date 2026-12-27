S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; cd $S/am
( SHOT=FIRE FL=1,4:.6 "$B" -b road_c.blend -y --python $V/chapter12/build_ch12_s08_police-line_v1.py -- $S/am/H_fire.blend $S/am/H_fire.png 64 1920 1080 < /dev/null > H_fire.txt 2>&1 ) &
( SHOT=WAIT "$B" -b road_c.blend -y --python $V/chapter12/build_ch12_s08_police-line_v1.py -- $S/am/H_wait.blend $S/am/H_wait.png 64 1920 1080 < /dev/null > H_wait.txt 2>&1 ) &
wait; grep -h "RENDERED\|Error\|line [0-9]" H_fire.txt H_wait.txt | grep -v HIP | cut -c1-160; date +%H:%M:%S
