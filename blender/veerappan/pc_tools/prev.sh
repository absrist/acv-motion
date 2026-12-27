# small moving previews of the people shots: builds each scene at 640x360, then every 2nd frame. bash prev.sh NAME ...
V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P=$S/am/pv; mkdir -p $P
for n in "$@"; do
  case $n in
    IN|LOOK) SHOT=$n DOME=$([ $n = LOOK ] && echo 40 || echo 46) "$B" -b $S/am/V_S03B.blend -y --python "$V/chapter12/build_ch12_s03b_two-men_v1.py" -- $P/$n.blend $P/${n}_t.png 16 640 360 60 < /dev/null > $P/$n.log 2>&1; F=$([ $n = IN ] && echo 168 || echo 216);;
    CAB) SHOT=CAB "$B" -b $S/am/V_S04.blend -y --python "$V/chapter12/build_ch12_s04_two-in-front_v1.py" -- $P/$n.blend $P/${n}_t.png 16 640 360 264 < /dev/null > $P/$n.log 2>&1; F=528;;
    MIRROR) SHOT=MIRROR MIR=$S/am/mir "$B" -b $S/am/V_S04.blend -y --python "$V/chapter12/build_ch12_s04_two-in-front_v1.py" -- $P/$n.blend $P/${n}_t.png 16 640 360 135 < /dev/null > $P/$n.log 2>&1; F=288;;
    COMES) "$B" -b $V/renders/from_mac/blend/CH12_S05_drive-off_v3.blend -y --python "$V/chapter12/build_ch12_s05_he-comes_v2.py" -- $P/$n.blend $P/${n}_t.png 16 640 360 120 < /dev/null > $P/$n.log 2>&1; F=216;;
  esac
  T0=$(date +%s); VEER_GPUDENOISE=1 VEER_NOISE=.08 VEER_BLUR=0 "$B" -b $P/$n.blend -y --python $V/flashback/render_frames_pc.py -- $P/$n/f_ 1 $F ${SMP:-20} 100 ${STEP:-2} < /dev/null >> $P/$n.log 2>&1; echo "$n $(ls $P/$n | wc -l) pictures in $(( $(date +%s)-T0 )) s, errors: $(grep -c 'Error' $P/$n.log)"
done
