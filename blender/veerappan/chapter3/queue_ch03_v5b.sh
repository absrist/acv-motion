#!/bin/bash
# The forest road is rendered on the PC tonight (PC, 24 Dec 23:53). This only waits for its clip on S: and copies it, so the drafts (which wait for queue_ch03_v[2345]*) get it.
# Gives up at 08:30: then the drafts go on with the still, and nobody renders it twice.
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter III v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; R="acv-pc:/S:/ACViO/Veerappan - The Man The Forest Hid/$P"; n=CH03_S03_forest-road_v2; LOG="$PWD/logs/long.log"
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }; W=$(mktemp -d)
while :; do
  if scp -q -p "$R/$n.mp4" "$W/a.mp4" </dev/null 2>/dev/null; then c=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$W/a.mp4" 2>/dev/null)
    if [ "$c" = 480 ]; then [ -f "$O/$n.mp4" ] || cp "$W/a.mp4" "$O/$n.mp4"; mkdir -p "$O/${n}_frames"; for f in $(seq 228 251); do scp -q -p "$R/${n}_frames/f_$(printf %04d $f).png" "$O/${n}_frames/" </dev/null 2>/dev/null; done; say "S03 FROM THE PC $c frames, $(ls "$O/${n}_frames" | wc -l | tr -d ' ') PNG for the samples test"; exit; fi; fi
  h=$(date +%H%M); [ "$h" \> 0830 ] && [ "$h" \< 2000 ] && { say "S03 not there by 08:30, going on without it"; exit; }; sleep 180
done
