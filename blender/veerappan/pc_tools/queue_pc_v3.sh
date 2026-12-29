#!/bin/bash
# queue_pc_v2.sh (28 Dec: as queue_pc.sh, and the temple flame, the 1 scene marked "byhand", is its last job: flame_pc.sh; scenes with a .post file get their rain: post.sh): the PC's part of the shared render list (motion/blender/veerappan/render_queue_v1.py), 1 scene after the other. Each finished one is checked, encoded, copied to S: and marked as done.
# Nothing happens before the user's yes (render_queue_v1.py open). Stop switch: STOP_PC in this folder (ends after the current frame). After a power cut: start it again, finished frames are skipped
# THE USER COMES FIRST (27 Dec): when FL Studio, Premiere, Audacity, After Effects or Photoshop opens, the render is stopped within about 5 seconds; it goes on by itself when they have been closed for 10 minutes (REST)
# 29 Dec: also while a video player is open (VLC, the user's player for .mp4, Media Player, Films & TV)
# 28 Dec, 15:45: it also gives way while a watching page plays (the page's title begins with PLAYING), so the film runs smoothly
playing(){ local b; for b in chrome msedge firefox brave; do tasklist //v //fo csv //fi "imagename eq $b.exe" 2>/dev/null | grep -o 'PLAYING[^",]*' | head -1 | grep . && return 0; done; return 1; }
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=$V/renders; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
Q="python -I $V/render_queue_v1.py"; export VEER_GPU=1 VEER_GPUDENOISE=1 VEER_DEPTH=16 VEER_STOP=$S/pv/STOP_PC; last=""; same=0; cnt(){ ls $R/${1}_frames 2>/dev/null | grep -c png; }
APPS=${APPS:-'^FL64\|^FL\.exe\|^Adobe Premiere\|^Audacity\|^AfterFX\|^Photoshop\|^vlc\|^Microsoft\.Media\.Pl\|^Video\.UI\|^wmplayer'}; busy(){ tasklist 2>/dev/null | grep -i -o "$APPS" | head -1 | grep . || playing; }
free_wait(){ local a t=0; a=$(busy) || return 0; echo "$(date +%T) PAUSED: $a is open"; while [ $t -lt ${REST:-600} ]; do sleep 10; if busy > /dev/null; then t=0; else t=$((t + 10)); fi; [ -e "$VEER_STOP" ] && return 1; done; same=0; last=""; echo "$(date +%T) goes on"; }
while [ ! -e "$VEER_STOP" ]; do
  free_wait || break
  set -- $($Q next PC); case "$1" in NOTHING) bash $S/pv/flame_pc.sh; break;; ENDING_S13_temple-flame_v1) bash $S/pv/flame_pc.sh || break; continue;; esac; B1=$R/final/$1.blend; [ -f "$B1" ] || B1=$R/$1.blend; [ -n "$1" ] && [ -f "$B1" ] || { echo "$(date +%T) $*"; break; }
  if [ "$1" = "$last" ]; then same=$((same + 1)); [ $same -ge 3 ] && { echo "$(date +%T) STUCK $1, see renders/logs/$1.log"; break; }; else last=$1; same=0; fi
  mkdir -p $R/${1}_frames $R/logs; if [ "$3" = own ]; then unset VEER_NOISE; else export VEER_NOISE=$3; fi
  n0=$(cnt $1); t0=$(date +%s); echo "$(date +%T) start $1 ($n0 of $2 there)"
  "$B" -b $B1 -y --python $V/flashback/render_frames_pc.py -- $R/${1}_frames/f_ 1 $2 0 ${PCT:-100} 1 < /dev/null >> $R/logs/$1.log 2>&1 & p=$!
  while kill -0 $p 2>/dev/null; do a=$(busy) && { kill -9 $p; echo "$(date +%T) stopped the render: $a opened"; }; sleep 3; done; wait $p 2>/dev/null
  n1=$(cnt $1); s=$(( n1 > n0 ? ($(date +%s) - t0) / (n1 - n0) : 0 )); echo "$(date +%T) $1: $n1 of $2, $s s a frame"
  free_wait || break
  [ "$n1" = "$2" ] || continue
  [ -n "$NOFIN" ] && { $Q done PC $1 $s; continue; }
  bash $S/pv/post.sh $1 $2 || { echo "$(date +%T) STOPS: post of $1"; break; }      # 28 Dec: the farm's night shots get their 2 tones and rain here
  bash $S/st/fin.sh $1 $2 "${4/_/ }" > $R/logs/fin_$1.txt 2>&1; grep -h "on S:\|not complete\|Error\|JUMP\|jump" $R/logs/fin_$1.txt | tail -3; grep -q "on S:" $R/logs/fin_$1.txt && $Q done PC $1 $s && bash $S/st/master.sh $1 "${4/_/ }"
done; echo "$(date +%T) QUEUE STOPS"; $Q list | tail -1
