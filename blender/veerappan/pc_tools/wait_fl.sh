#!/bin/bash
# The user works in FL Studio (28 Dec, 18:39: "Pause it for sometime, I will be using the FL in another 10 minutes"). This waits until FL Studio was open and then stayed closed for QUIET minutes, then starts the PC's render loop again.
# Looks once a minute, nothing else runs meanwhile. End it with TaskStop, or: touch STAY_OFF in this folder (then nothing starts by itself)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; QUIET=${QUIET:-30}
fl(){ tasklist 2>/dev/null | grep -qi '^FL64\|^FL\.exe'; }
until fl; do [ -e $S/pv/STAY_OFF ] && { echo "$(date +%T) STAY_OFF: ends"; exit; }; sleep 60; done; echo "$(date +%T) FL Studio is open"
t=0; while [ $t -lt $QUIET ]; do sleep 60; [ -e $S/pv/STAY_OFF ] && { echo "$(date +%T) STAY_OFF: ends"; exit; }; if fl; then [ $t -gt 0 ] && echo "$(date +%T) FL Studio is open again"; t=0; else t=$((t + 1)); [ $t = 1 ] && echo "$(date +%T) FL Studio closed, $QUIET quiet minutes from now"; fi; done
echo "$(date +%T) goes on"; rm -f $S/pv/STOP_PC; unset VEER_LIST VEER_QUEUE; exec bash $S/pv/queue_pc_v3.sh
