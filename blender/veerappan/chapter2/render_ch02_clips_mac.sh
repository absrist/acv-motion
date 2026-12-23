#!/bin/bash
# Chapter II full clips on the Mac GPU, one Blender at a time (user's yes on S01 and S07, 23 Dec 13:39). Safe to run again: frames on disk are skipped.
#   bash render_ch02_clips_mac.sh "<blend>:<clip name>:<last frame>:<samples>" ...      log: logs/clips.log
cd "$(dirname "$0")"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Chapter II v1"; LOG="$PWD/logs/clips.log"; mkdir -p "$O"
for p in "$@"; do IFS=: read -r blend name last smp <<< "$p"; F="$O/${name}_frames"; mkdir -p "$F"
  while pgrep -qfi "blender -b"; do sleep 2; done
  echo "$(date '+%F %T') start $name" >> "$LOG"
  caffeinate -i blender -b "$blend" --python ../flashback/render_frames_mac.py -- "$F/f_" 1 "$last" "$smp" 100 >> "$LOG" 2>&1
  echo "$(date '+%F %T') frames $name $(ls "$F" | grep -c '^f_.*png$')/$last" >> "$LOG"
done
echo "$(date '+%F %T') ALL DONE" >> "$LOG"
