#!/bin/bash
# Deletes the single pictures of ONE finished Veerappan scene on the Mac, to make room while the PC is away (Mac, 31 Dec 2026).
# The user's yes, 31 Dec about 13:31: "Yes please, ask it to delete the files which are not required". Covers only frames Mac/<NAME>/f_*.png of a scene the Mac rendered.
#   bash clear_pictures.sh NAME looked      ("looked" = the clip was looked at: 9 pictures, worst blink picture; nothing to repair)
# It checks first: rendered by the queue, clip whole, clean master whole (read from start to end), all pictures there. Anything not right: nothing goes.
# The empty folder stays, so move_frames_mac.sh still copies the master to S: when the PC is back (its line "not N pictures" is then normal).
n="$1"; [ "$2" = looked ] || { echo "first look at the clip, then: $0 $n looked"; exit 1; }
F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; Q="$F/05 Videos/Blender/Queue VI to the Ending"; ST="$Q/state Mac"; D="$Q/frames Mac/$n"
no(){ echo "NOTHING deleted, $n: $*"; exit 1; }
l=$(grep "^$n " "$ST/tomove.txt" | tail -1); [ -n "$l" ] || no "not in tomove.txt"; read -r _ fr d <<< "$l"
[ -f "$ST/logs/$n.made" ] || no "clip not made by the queue"; grep -q "^$n " "$ST/failed.txt" "$ST/hold.txt" && no "in failed or hold"
c="$F/05 Videos/Graphics/${d//_/ }/$n.mp4"; m="$F/05 Videos/Masters 10-bit/${d//_/ }/$n.mov"
[ "$(find "$D" -maxdepth 1 -name 'f_*.png' | wc -l | tr -d ' ')" = "$fr" ] || no "not $fr pictures"
for v in "$c" "$m"; do [ -f "$v" ] || no "missing: $v"
  o=$(ffmpeg -v error -xerror -i "$v" -map 0:v -fps_mode passthrough -f null -progress pipe:1 - 2>&1 </dev/null) || no "does not read whole: $v"
  [ "$(echo "$o" | sed -n 's/^frame= *//p' | tail -1)" = "$fr" ] || no "not $fr pictures in $v"; done
mb=$(du -sm "$D" | cut -f1); find "$D" -maxdepth 1 -type f -name 'f_*.png' -delete
echo "$n $fr pictures $mb MB $(date '+%d %b %H:%M')" | tee -a "$ST/deleted_pictures.txt"
