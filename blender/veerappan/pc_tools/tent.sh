# the tent: starts when the graphics card has been free (under 6 GB used) for 90 s in a row
M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=$M/renders; N=CH02_S08_tent-in-white_v1; k=0
while [ $k -lt 9 ]; do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | tr -d ' \r'); if [ "$u" -lt 6000 ]; then k=$((k+1)); else k=0; fi; sleep 10; done
echo "$(date +%T) start"; export VEER_GPU=1 VEER_GPUDENOISE=1 VEER_DEPTH=16
for r in "384 384" "1 384"; do "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b $R/$N.blend -y --python $M/flashback/render_frames_pc.py -- $R/${N}_frames/f_ $r 96 100 1 < /dev/null >> $R/logs/$N.log 2>&1; done
echo "$(date +%T) done $(ls $R/${N}_frames | wc -l)"
