V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P=$S/am/pv
SHOT=CAB "$B" -b $S/am/V_S04.blend -y --python "$V/chapter12/build_ch12_s04_two-in-front_v1.py" -- $P/CAB.blend $P/CAB_t.png 16 640 360 264 < /dev/null > $P/CAB.log 2>&1
"$B" -b $P/CAB.blend -y --python $S/am/few.py -- $P/CAB/f_ "1-528/4,528" < /dev/null > $S/am/few_CAB.log 2>&1
"$B" -b $P/CAB.blend -y --python $S/am/big.py -- $S/am/big/CAB2 64 300 < /dev/null 2>&1 | grep "big\]" >> $S/am/few_CAB.log
