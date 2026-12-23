#!/bin/bash
# the long renders of Chapter II (user's yes, 23 Dec), one Blender at a time; safe to run again: finished frames, blends and clips are skipped.
# settings: logs/set_<clip> (samples, leaf bounces, fast mist).  -y: the rain is a scripted driver, a saved file would not run it without.
cd "$(dirname "$0")"; P="05 Videos/Blender/Chapter II v1"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/$P"; LOG="$PWD/logs/long.log"; B="blender -b --factory-startup --python"
say() { echo "$(date '+%F %T') $*" >> "$LOG"; }
free() { while pgrep -qfi "blender -b"; do sleep 1; done; }
enc() { ffmpeg -v error -n -framerate 24 -i "$O/$1_frames/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$1.mp4" >> "$LOG" 2>&1 && say "ENCODED $1" && bash ../../../../scripts/to_s.sh "$P/$1.mp4" >> "$LOG" 2>&1; }
clip() { # <clip name> <frames> <blend> <build command...>
  n=$1 last=$2 bl=$3; shift 3; F="$O/${n}_frames"; mkdir -p "$F"; [ -f "$O/$n.mp4" ] && return; [ -f "logs/skip_$n" ] && { say "SKIP $n (the PC has it)"; return; }; free; [ -f "logs/skip_$n" ] && return
  [ -f "$bl" ] || { say "build $n"; caffeinate -i "$@" > "logs/build_$n.log" 2>&1; [ -f "$bl" ] || { say "FAILED build $n"; return; }; }
  # frame 1 at 160 samples and 2 faster ways (try_settings.py). 64 samples unless it differs too much (under 33 dB): then 96. Fast mist only if it is as close and saves 15 %
  if [ ! -f "logs/set_$n" ]; then mkdir -p logs/try; T="logs/try/${n}_"; caffeinate -i blender -b -y "$bl" --python try_settings.py -- "$PWD/$T" > "${T}log" 2>&1
    db() { ffmpeg -hide_banner -i "${T}full.png" -i "${T}$1.png" -lavfi psnr -f null - 2>&1 | sed -n 's/.*average:\([0-9.a-z]*\).*/\1/p'; }; tm() { sed -n "s/^TRY $1 //p" "${T}log"; }
    a=$(db fast) b=$(db fastmist) ta=$(tm fast) tb=$(tm fastmist); set -- $(awk -v a="$a" -v b="$b" -v ta="$ta" -v tb="$tb" 'BEGIN{ if (a+0<33) print "96 32 0"; else if (b+0>=a-0.5 && tb+0<ta*.85) print "64 12 1"; else print "64 12 0" }')
    echo "$*" > "logs/set_$n"; say "TRY $n: full $(tm full) s, fast $ta s $a dB, fast mist $tb s $b dB -> samples, leaf bounces, mist: $*"; fi
  read -r s tmax mist < "logs/set_$n"; export VOL_BIASED=$mist TMAX=$tmax GPU_DN=1 DUAL="$(cat "logs/dual_$n" 2>/dev/null)"
  say "START $n $s samples"; caffeinate -i blender -b -y "$bl" --python ../flashback/render_frames_mac.py -- "$F/f_" 1 "$last" "$s" 100 >> "$LOG" 2>&1
  c=$(ls "$F" | grep -c '^f_.*png$'); say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] && enc "$n" & sleep 1
}
free
clip CH02_S04_hut-outside_v1 504 "$PWD/ch02_hut_outside_v2.blend" $B build_ch02_hut_v2.py -- outside "$PWD/ch02_hut_outside_v2.blend" - 160 1
clip CH02_S05_hut-inside_v1 576 "$PWD/ch02_hut_inside_v2.blend" $B build_ch02_hut_v2.py -- inside "$PWD/ch02_hut_inside_v2.blend" - 160 1
clip CH02_S07_statue_v1 504 "$PWD/ch02_s07_statue_v1_504.blend" false
clip CH02_S08_camera-tent_v1 384 "$PWD/ch02_s08_camera-tent_v2.blend" $B build_ch02_s08_camera-tent_v2.py -- "$PWD/ch02_s08_camera-tent_v2.blend" "" 160
clip CH02_S13_viewfinder_v1 384 "$PWD/ch02_s13_viewfinder_v2.blend" $B build_ch02_s13_viewfinder_v2.py -- "$PWD/ch02_s13_viewfinder_v2.blend" - 160
clip CH02_S10_elephant-trick_v1 384 "$PWD/ch02_s10_elephant_v3.blend" $B build_ch02_s10_elephant_v3.py -- "$PWD/ch02_s10_elephant_v3.blend" "" 160
clip CH02_S03_footprints_v1 384 "$PWD/ch02_s03_footprints_v2.blend" $B build_ch02_s03_footprints_v2.py -- "$PWD/ch02_s03_footprints_v2.blend" "" 160
wait; say "ALL DONE"
