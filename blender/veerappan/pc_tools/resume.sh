# goes on where the 3 renders were paused (26 Dec 01:17): finished frames are skipped. resume.sh day | tent
O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=$M/renders; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P=$M/flashback/render_frames_pc.py
case $1 in
day) (VEER_GPU=0 nice -n 5 "$B" -t 10 -b $O/day108.blend -y --python $P -- $O/day108_c/f_ 1 120 12 45 2 < /dev/null > $R/logs/CH07_S02_day-108_preview_v2.log 2>&1) & (VEER_GPU=0 nice -n 5 "$B" -t 10 -b $O/day108.blend -y --python $P -- $O/day108_c/f_ 121 240 12 45 2 < /dev/null > $R/logs/CH07_S02_day-108_preview_v2b.log 2>&1) & wait; echo "day108 $(ls $O/day108_c | wc -l) of 120";;
tent) N=CH02_S08_tent-in-white_v1; VEER_GPU=1 VEER_GPUDENOISE=1 VEER_DEPTH=16 "$B" -b $R/$N.blend -y --python $P -- $R/${N}_frames/f_ 1 384 96 100 1 < /dev/null >> $R/logs/$N.log 2>&1; echo "tent $(ls $R/${N}_frames | wc -l) of 384";;
esac
