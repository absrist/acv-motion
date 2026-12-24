#!/bin/bash
# the long renders of Chapter III (user's yes, "Yes, start", 24 Dec 19:40, through the PC). One Blender at a time; safe to run again: finished frames and clips are skipped.
# 1) every shot: frames 1, middle, last at full quality (they count for the final) and a small preview of the move (every 2nd frame).  2) a shot renders only after it was looked at: touch logs/ok_<clip>
# HELD 24 Dec 19:43 (user, through the PC: low-poly, minimal, real textures): logs/hold_<clip> keeps a scene out; the maps and S06 go on (19:44).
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
# the wall's 4 seasons in 4K, for the slow push (approved: evening; the 3 others are looked at first)
season() { t="stills/s08_jail-wall_v2_$1_4k.png"; [ -f "$t" ] && return; free; say "season $1"; SEASON=$1 FB1_RES=3840x2160 caffeinate -i blender -b --factory-startup --python build_ch03_s08_jail-wall_v2.py -- "$PWD/ch03_s08_jail-wall_v2_$1.blend" "$PWD/$t" 160 1 > "logs/s08_$1.log" 2>&1; [ -f "$t" ] && say "PREVIEW season $1" || say "Error season $1"; }
# the 4 maps: a small preview of everything first, then (ok_<map>) the layers
MAPS="S01-Ramapura-v1:CH03_S01_ramapura-map_v1:216:plate,places,dates S03m-ForestRoad-v1:CH03_S03m_forest-road-map_v1:312:plate,routes,places,dates S05-Villages-v1:CH03_S05_villages-map_v1:888:plate,routes,places S15-Delhi-v1:CH03_S15_delhi-map_v1:192:plate,routes,places"
REM=$(cd ../../../acv-remotion && pwd); BU="$PWD/previews/map_bundle"; G="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH03 v1/Maps"; mkdir -p "$G"
bundle() { [ -f "$BU/index.html" ] || (cd "$REM" && npx remotion bundle src/index.ts --out-dir "$BU" >> "$OLDPWD/logs/maps.log" 2>&1); }
rr() { (cd "$REM" && caffeinate -i npx remotion render "$BU" "$@" --log=error </dev/null) >> logs/maps.log 2>&1; }
mpre() { IFS=: read -r c n fr ls <<< "$1"; [ -f "previews/$n.mp4" ] && return; free; bundle; rr "VEER-CH03-$c-all" "$PWD/previews/$n.mp4" --scale=0.5 --crf 18; [ -f "previews/$n.mp4" ] && say "PREVIEW $n" || say "Error preview $n"; }
mgo() { IFS=: read -r c n fr ls <<< "$1"; free; bundle; for l in ${ls//,/ }; do
    if [ $l = plate ]; then o="$G/${n%_v1}_plate_v1.mp4"; [ -f "$o" ] || rr "VEER-CH03-$c-plate" "$o" --image-format=png --crf 14 --color-space=bt709
    else o="$G/${n%_v1}_${l}_v1.mov"; [ -f "$o" ] || rr "VEER-CH03-$c-$l" "$o" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le; fi
    k=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$o" 2>/dev/null); [ "$k" = "$fr" ] && say "map $n $l $k" || { say "Error map $n $l: ${k:-0} frames, wanted $fr"; touch "logs/skip_$n"; return; }; done; touch "logs/done_$n"; say "ENCODED $n"; }
for s in $SHOTS; do [ -f "logs/hold_${s%%:*}" ] || pre "$s"; done; [ -f logs/hold_seasons ] || for q in evening rain winter dry; do season $q; done; for m in $MAPS; do mpre "$m"; done; say "PREVIEWS DONE"
while true; do left=0; did=0
  for m in $MAPS; do IFS=: read -r c n fr ls <<< "$m"; [ -f "logs/done_$n" ] && continue; left=1; [ -f "logs/ok_$n" ] && [ ! -f "logs/skip_$n" ] || continue; mgo "$m"; did=1; break; done; [ $did = 1 ] && continue
  for s in $SHOTS; do IFS=: read -r n last bl <<< "$s"; [ -f "$O/$n.mp4" ] || [ -f "logs/hold_$n" ] && continue; left=1; [ -f "logs/ok_$n" ] && [ ! -f "logs/skip_$n" ] || continue
    F="$O/${n}_frames"; say "START $n"; rf "$bl.blend" --python $RF -- "$F/f_" 1 "$last" 160 100; c=$(ls "$F" | grep -c '^f_.*png$'); say "FRAMES $n $c/$last"; [ "$c" -eq "$last" ] && enc "$n" || { say "STOPPED $n"; touch "logs/skip_$n"; }; did=1; break; done
  [ $left = 0 ] && break; [ $did = 0 ] && sleep 10; done; say "ALL DONE"
