# waits for the camp at night, then renders the approved new camera moves, small ones first. Stop switch STOP_PC ends it too
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; R=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders
until [ "$(ls $R/CH05_S01_camp-night_v2_frames | grep -c png)" -ge 384 ]; do [ -e $S/pv/STOP_PC ] && { echo "stopped before start"; exit; }; sleep 20; done; sleep 25
bash $S/pv/pc_queue.sh CH08_C_court-office_v2:1:384 CH06_A_desk_v2:1:384 CH12_F_two-stacks_v2:1:480 CH05_S13_tap_v5:1:384 CH05_S04_farm-day_v2:1:384 CH05_S08_lantern_v4:1:384 CH05_S09_search_v3:1:384
echo "CHAIN DONE"
