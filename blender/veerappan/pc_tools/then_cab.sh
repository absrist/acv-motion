# waits until the running cab preview has ended, then renders the pictures that are missing (the old, torn ones were taken out)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan
while [ ! -s $S/am/pv_e.txt ]; do sleep 4; done
VEER_GPUDENOISE=1 VEER_NOISE=.08 VEER_BLUR=0 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b $S/am/pv/CAB.blend -y --python $V/flashback/render_frames_pc.py -- $S/am/pv/CAB/f_ 1 528 20 100 2 < /dev/null > $S/am/pv/CAB2.log 2>&1; echo "CAB complete: $(ls $S/am/pv/CAB | wc -l)" >> $S/am/pv_e.txt
