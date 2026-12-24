#!/bin/bash
# the long renders of Chapter III (user's yes, "Yes, start", 24 Dec 19:40, through the PC). One Blender at a time; safe to run again: finished frames and clips are skipped.
# 1) every shot: frames 1, middle, last at full quality (they count for the final) and a small preview of the move (every 2nd frame).  2) a shot renders only after it was looked at: touch logs/ok_<clip>
# 160 samples, exactly as the approved stills.   logs/skip_<clip> = leave it out for now.   log: logs/long.log
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter III v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; LOG="$PWD/logs/long.log"; RF=../flashback/render_frames_mac.py
SHOTS="CH03_S09_door_v1:384:ch03_s09_door_v1 CH03_S02_verandah_v1:384:ch03_s02_verandah_v2 CH03_S14_bench_v1:384:ch03_s14_bench_v2 CH03_S06_mmhills_v1:384:ch03_s06_mmhills_v3 CH03_S13_court_v1:384:ch03_s13_court_v3 CH03_S03_forest-road_v1:480:ch03_s03_forest-road_v5"
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
free() { while pgrep -qf "[Bb]lender -b"; do sleep 1; done; }
rf() { free; caffeinate -i blender -b -y "$@" >> logs/blender_long.log 2>&1; }
enc() { ffmpeg -v error -n -framerate 24 -i "$O/$1_frames/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$1.mp4" >> "$LOG" 2>&1 && say "ENCODED $1"; }
pre() { IFS=: read -r n last bl <<< "$1"; F="$O/${n}_frames"; V="previews/$n"; [ -f "$V.mp4" ] && return; mkdir -p "$F" "$V"; say "pre $n"
  rf "$bl.blend" --python $RF -- "$F/f_" 1 "$last" 160 100 $((last/2-1)); rf "$bl.blend" --python $RF -- "$V/p_" 1 "$last" 24 25 2
  ffmpeg -v error -y -framerate 12 -pattern_type glob -i "$V/p_*.png" -c:v libx264 -crf 16 -pix_fmt yuv420p "$V.mp4" >> "$LOG" 2>&1; say "PREVIEW $n $(ls "$V" | grep -c png)"; }
for s in $SHOTS; do pre "$s"; done; say "PREVIEWS DONE"
while true; do left=0; did=0
  for s in $SHOTS; do IFS=: read -r n last bl <<< "$s"; [ -f "$O/$n.mp4" ] && continue; left=1; [ -f "logs/ok_$n" ] && [ ! -f "logs/skip_$n" ] || continue
    F="$O/${n}_frames"; say "START $n"; rf "$bl.blend" --python $RF -- "$F/f_" 1 "$last" 160 100; c=$(ls "$F" | grep -c '^f_.*png$'); say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] && enc "$n" || { say "STOPPED $n"; touch "logs/skip_$n"; }; did=1; break; done
  [ $left = 0 ] && break; [ $did = 0 ] && sleep 10; done; say "ALL DONE"
