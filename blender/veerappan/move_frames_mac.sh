#!/bin/bash
# Moves the single pictures of finished clips from the Mac to the PC (Mac, 27 Dec 2026). Started by queue_mac.sh after each clip, runs beside the next render; can be started again at any time.
#   bash move_frames_mac.sh <state folder> <frames folder>        reads <state>/tomove.txt: NAME FRAMES FOLDER
# 1. the clean master goes to S: 05 Videos/Masters 10-bit/<FOLDER>/. 2. the pictures are copied to the PC. 3. every name and size is compared. 4. only then the Mac's copy goes. Anything not equal: nothing is removed.
ST="$1"; X="$2"; F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; P="${VEER_FRAMES_PC:-C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/from_mac}"; say(){ echo "$(date +%H:%M) $*"; }
mkdir "$ST/move.lock" 2>/dev/null || { p=$(cat "$ST/move.lock/pid" 2>/dev/null); [ -n "$p" ] && kill -0 "$p" 2>/dev/null && exit 0; }; echo $$ > "$ST/move.lock/pid"; trap 'rm -f "$ST/move.lock/pid"; rmdir "$ST/move.lock" 2>/dev/null' EXIT
while true; do again=0
  while read -r n fr d <&3; do D="$X/$n"; grep -q "^$n " "$ST/moved.txt" 2>/dev/null && continue; [ -d "$D" ] || continue
    ssh -o ConnectTimeout=10 -o BatchMode=yes acv-pc hostname </dev/null >/dev/null 2>&1 || exit 0      # PC off: after the next clip
    M="05 Videos/Masters 10-bit/${d//_/ }/$n.mov"; o=$(bash ~/Documents/ACV-CLAUDE-Tools/scripts/to_s.sh "$M" </dev/null | head -1); case "$o" in ok*|have*) ;; *) say "move error $n: master not on S: ($o)"; continue;; esac
    w="$P/${n}_frames"; t=$(date +%s); a=$(cd "$D" && stat -f "%N %z" f_*.png | sort)
    [ "$(echo "$a" | wc -l | tr -d ' ')" = "$fr" ] || { say "move error $n: not $fr pictures"; continue; }
    ssh acv-pc "New-Item -ItemType Directory -Force -Path '$w' | Out-Null" </dev/null; scp -q "$D"/f_*.png "acv-pc:$w/" </dev/null || { say "move error $n: copy broke off, it is tried again later"; continue; }
    b=$(ssh acv-pc "Get-ChildItem '$w' -Filter 'f_*.png' | ForEach-Object { \$_.Name + ' ' + \$_.Length }" </dev/null 2>/dev/null | tr -d '\r' | LC_ALL=C sort); a=$(echo "$a" | LC_ALL=C sort)
    if [ -n "$b" ] && [ "$a" = "$b" ]; then s=$(( $(date +%s) - t + 1 )); mb=$(du -sm "$D" | cut -f1); find "$D" -maxdepth 1 -name 'f_*.png' -delete; rmdir "$D" 2>/dev/null; echo "$n $fr $(date '+%d %b %H:%M')" >> "$ST/moved.txt"; say "moved $n: $fr pictures now on the PC, $mb MB, $((mb / s)) MB/s"; again=1
    else say "move error $n: names or sizes differ, nothing removed"; fi
  done 3< <(cat "$ST/tomove.txt" 2>/dev/null); [ $again = 1 ] || break; done
