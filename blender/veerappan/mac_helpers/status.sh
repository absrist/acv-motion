#!/bin/bash
# the 30-minute check in one go: messages, PC, loop, space, power (Mac, 2 Jan 2027)
Q="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending"; date; bash ~/claude-memory/msg.sh list | cut -c1-130; ssh -o ConnectTimeout=8 -o BatchMode=yes acv-pc hostname </dev/null 2>&1 | tail -1; tail -2 "$Q/state Mac/logs/loop.log" | cut -c1-170; l=$(ls -t "$Q/state Mac/logs/"*_v*.log | head -1); basename "$l"; grep FRAME "$l" | tail -1; df -g ~ | awk 'NR==2{print $4" GB free"}'; pmset -g batt | tail -1
