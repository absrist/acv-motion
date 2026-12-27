# after day 108: the night walk's mist band, from frame 432 backwards, straight into band/ on S:. Stop switch: STOP_PC
O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; D="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Cold open v1/INTRO_S05b_night-walk_v3_soft-mist"
export VEER_GPU=1 VEER_GPUDENOISE=1 VEER_DEPTH=16 VEER_STOP=$O/STOP_PC
for i in $(seq 1 700); do [ -e $VEER_STOP ] && { echo "stopped before the start"; exit; }; n=$(ls $M/renders/CH07_S02_day-108_walk_v2_frames | grep -c png); [ "$n" -ge 384 ] && ! tasklist | grep -qi "^blender.exe" && break; sleep 10; done
n=$(ls $M/renders/CH07_S02_day-108_walk_v2_frames | grep -c png); [ "$n" -lt 384 ] && { echo "day 108 has only $n frames, band not started"; exit; }
echo "$(date +%T) band starts"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$D/INTRO_S05b_night-walk_v3_band_packed.blend" -y --python $M/flashback/render_frames_pc.py -- "$D/band/f_" 151 432 96 100 -1 < /dev/null >> $M/renders/logs/INTRO_S05b_night-walk_v3_band.log 2>&1; echo "$(date +%T) band ends: $(ls "$D/band" | grep -c png) frames"
