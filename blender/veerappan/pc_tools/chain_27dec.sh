# the approved new camera moves, after the power cut of 27 Dec 08:05. Frames on disk are skipped, so it can be started again any time. Stop switch: STOP_PC
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad
bash $S/pv/pc_queue.sh CH08_C_court-office_v2:1:384
export VEER_NOISE=.05      # the ones that had not begun: 28% faster, same picture (tested 27 Dec)
bash $S/pv/pc_queue.sh CH06_A_desk_v2:1:384 CH12_F_two-stacks_v2:1:480 CH05_S13_tap_v5:1:384 CH05_S04_farm-day_v2:1:384 CH05_S08_lantern_v4:1:384 CH05_S09_search_v3:1:384
echo "CHAIN DONE"
