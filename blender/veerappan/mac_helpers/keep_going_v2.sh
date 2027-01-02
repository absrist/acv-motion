#!/bin/bash
# Mac, 2 Jan 2027: the PC adds scenes one by one. Starts queue_mac_v2.sh whenever the list has a scene for the Mac; looks every 2 minutes.
#   touch "<state Mac>/LAST"  = the PC wrote "that was the last one": end when nothing is left.   touch STOP = end after the running clip.
# Space: MINGB=12 is enough while the PC is on, because every finished scene's pictures (3 to 4 GB) move to the PC.
C=~/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; ST="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/state Mac"
export MINGB=${MINGB:-12}
while true; do
  [ -f "$ST/STOP" ] && { echo "$(date +%H:%M) keep_going: stopped by the file STOP"; break; }
  l=$(ssh -o ConnectTimeout=10 -o BatchMode=yes acv-pc 'python -I C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/render_queue_v1.py list' </dev/null 2>/dev/null | tr -d '\r')
  if echo "$l" | grep -qE "first choice Mac|Mac running"; then
    o=$(mktemp); bash "$C/queue_mac_v2.sh" 2>&1 | tee "$o"; if grep -q "error: only" "$o"; then      # v2 (3 Jan): first the finished pictures move to the PC, then there is room again; gives up after 30 minutes
      rm -f "$o"; ok=0; for i in $(seq 1 30); do pgrep -f move_frames_mac.sh >/dev/null || bash "$C/move_frames_mac.sh" "$ST" "$(dirname "$ST")/frames Mac"; sleep 60; [ "$(df -g "$HOME" | awk 'NR==2{print $4}')" -ge "$MINGB" ] && { ok=1; break; }; done
      [ $ok = 1 ] && { echo "$(date +%H:%M) room again, goes on"; continue; }; echo "$(date +%H:%M) error: still too little room, stopped"; break; fi; rm -f "$o"
  elif [ -n "$l" ] && [ -f "$ST/LAST" ]; then echo "$(date +%H:%M) DONE, the PC's last scene is finished"; break; fi
  sleep 120
done
