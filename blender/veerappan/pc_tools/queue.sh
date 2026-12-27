M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; R=$M/renders; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
until grep -q "^DONE" $R/logs/INTRO_S04b_farm-people_v1.log; do sleep 5; done
export VEER_GPU=1 VEER_GPUDENOISE=1
r() { echo "$(date +%T) start $1"; VEER_DEPTH=$6 "$B" -b "$1" -y --python $M/flashback/render_frames_pc.py -- "$2" $3 $4 $5 $7 $8 < /dev/null >> "$9" 2>&1; echo "$(date +%T) end $1"; }
r $O/day108.blend $O/day108_f/f_ 1 240 24 8 50 1 $R/logs/CH07_S02_day-108_preview_v2.log
r $O/s18.blend $O/s18_f/f_ 1 600 24 8 50 2 $R/logs/CH05_S18_track_preview_v2.log
r $R/CH02_S08_tent-in-white_v1.blend $R/CH02_S08_tent-in-white_v1_frames/f_ 384 384 96 16 100 1 $R/logs/CH02_S08_tent-in-white_v1.log
r $R/CH02_S08_tent-in-white_v1.blend $R/CH02_S08_tent-in-white_v1_frames/f_ 1 384 96 16 100 1 $R/logs/CH02_S08_tent-in-white_v1.log
echo ALL DONE
