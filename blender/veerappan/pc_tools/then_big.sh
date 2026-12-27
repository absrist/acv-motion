#!/bin/bash
# then_big.sh: waits until the approved list of 26 Dec is through on the PC, then the 24 stills in 4K, then the big list (Chapters VI to the Ending). The user's yes: 27 Dec 12:50
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; unset VEER_LIST VEER_QUEUE
while ps -ef | grep -v grep | grep -q "pv/queue_pc.sh"; do [ -e $S/pv/STOP_PC ] && { echo STOPPED; exit; }; sleep 20; done
echo "$(date +%T) the approved list is through: 4K stills"; NOT="CH11_S06_bus-stop-wide_v1 CH11_S06_bus-stop-wide" bash $S/pv/stills4k_pc.sh
echo "$(date +%T) the big list"; exec bash $S/pv/queue_pc.sh
