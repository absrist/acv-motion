#!/bin/bash
# the long renders of Chapter II (user's yes, 23 Dec), one Blender at a time; safe to run again: finished frames, blends and clips are skipped.
# samples: logs/smp_<clip> if that file is there, else 160.  -y: the rain is a scripted driver, a saved file would not run it without.
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter II v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; LOG="$PWD/logs/long.log"; B="blender -b --factory-startup --python"
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
r1() { VOL_BIASED=$1 caffeinate -i blender -b -y "$bl" --python ../flashback/render_frames_mac.py -- "$2" 1 1 "$s" 100 >> "$LOG" 2>&1; }      # frame 1 only
free() { while pgrep -qfi "blender -b"; do sleep 1; done; }
enc() { ffmpeg -v error -n -framerate 24 -i "$O/$1_frames/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$1.mp4" >> "$LOG" 2>&1 && say "ENCODED $1" && bash ../../../../scripts/to_s.sh "$P/$1.mp4" >> "$LOG" 2>&1; }
clip() { # <clip name> <frames> <blend> <build command...>
  n=$1 last=$2 bl=$3; shift 3; F="$O/${n}_frames"; mkdir -p "$F"; [ -f "$O/$n.mp4" ] && return; free
  [ -f "$bl" ] || { say "build $n"; caffeinate -i "$@" > "logs/build_$n.log" 2>&1; [ -f "$bl" ] || { say "FAILED build $n"; return; }; }
  s=$(cat "logs/smp_$n" 2>/dev/null || echo 160)
  # faster mist: frame 1 both ways; the fast way only if the 2 pictures match (42 dB or more). The choice stays in logs/vol_<clip>
  if [ ! -f "logs/vol_$n" ]; then mkdir -p logs/tb; rm -f "logs/tb/${n}_"*; t0=$(date +%s); r1 0 "$F/f_"; t1=$(date +%s); r1 1 "$PWD/logs/tb/${n}_"; t2=$(date +%s)
    db=$(ffmpeg -hide_banner -i "$F/f_0001.png" -i "logs/tb/${n}_0001.png" -lavfi psnr -f null - 2>&1 | sed -n 's/.*average:\([0-9.a-z]*\).*/\1/p'); v=0
    awk -v d="$db" 'BEGIN{exit !(d=="inf" || d+0>=42)}' && [ $((t2-t1)) -lt $((t1-t0)) ] && { v=1; mv "$F/f_0001.png" "logs/tb/${n}_normal.png"; cp "logs/tb/${n}_0001.png" "$F/f_0001.png"; }
    echo $v > "logs/vol_$n"; say "MIST $n: $db dB, normal $((t1-t0)) s, fast $((t2-t1)) s with loading, fast=$v"; fi
  export VOL_BIASED=$(cat "logs/vol_$n")
  if [ "$n" = CH02_S04_hut-outside_v1 ] && [ ! -f logs/t96/f_0008.png ]; then mkdir -p logs/t96; caffeinate -i blender -b -y "$bl" --python ../flashback/render_frames_mac.py -- "$PWD/logs/t96/f_" 1 8 96 100 >> "$LOG" 2>&1; fi
  say "START $n $s samples, fast mist $VOL_BIASED"; caffeinate -i blender -b -y "$bl" --python ../flashback/render_frames_mac.py -- "$F/f_" 1 "$last" "$s" 100 >> "$LOG" 2>&1
  c=$(ls "$F" | grep -c '^f_.*png$'); say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] && enc "$n" & sleep 1
}
free
clip CH02_S04_hut-outside_v1 504 "$PWD/ch02_hut_outside_v2.blend" $B build_ch02_hut_v2.py -- outside "$PWD/ch02_hut_outside_v2.blend" - 160 1
clip CH02_S05_hut-inside_v1 576 "$PWD/ch02_hut_inside_v2.blend" $B build_ch02_hut_v2.py -- inside "$PWD/ch02_hut_inside_v2.blend" - 160 1
clip CH02_S08_camera-tent_v1 384 "$PWD/ch02_s08_camera-tent_v2.blend" $B build_ch02_s08_camera-tent_v2.py -- "$PWD/ch02_s08_camera-tent_v2.blend" "" 160
clip CH02_S13_viewfinder_v1 384 "$PWD/ch02_s13_viewfinder_v2.blend" $B build_ch02_s13_viewfinder_v2.py -- "$PWD/ch02_s13_viewfinder_v2.blend" - 160
clip CH02_S10_elephant-trick_v1 384 "$PWD/ch02_s10_elephant_v3.blend" $B build_ch02_s10_elephant_v3.py -- "$PWD/ch02_s10_elephant_v3.blend" "" 160
clip CH02_S03_footprints_v1 384 "$PWD/ch02_s03_footprints_v2.blend" $B build_ch02_s03_footprints_v2.py -- "$PWD/ch02_s03_footprints_v2.blend" "" 160
clip CH02_S07_covered-statue_v1 504 "$PWD/ch02_s07_statue_v1_504.blend" false
wait; say "ALL DONE"
