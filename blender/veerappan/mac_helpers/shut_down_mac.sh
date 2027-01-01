#!/bin/bash
# Shuts the Mac down 75 s after the chat's last reply. Still on 4 min later and nobody at the Mac: 1 more try; then a line to the PC.
# Use only on the user's yes, after every task and timer of the chat is stopped (else the Claude app vetoes it).
idle() { ioreg -c IOHIDSystem | awk '/HIDIdleTime/{print int($NF/1000000000); exit}'; }
off() { osascript -e 'tell application "System Events" to shut down'; }
sleep 75; off; sleep 240
[ "$(idle)" -gt 300 ] && { off; sleep 240; }
echo "The shutdown did not work (see ~/Library/Logs/Claude/main.log, 'vetoed'). The Mac is still on or asleep; all its work is done and on S:." | bash ~/claude-memory/msg.sh send pc "The Mac did NOT switch off"
