#!/bin/bash
# Veerappan_cold_open_cut_v2 (PC, 22 Dec 23:40): scenes 1 to 8 with today's plates and layers, 0.5 s dissolves as in cut v1, picture only. Mac only.
# S01 runs its full 20 s, the record card 8 s (Shot List). The day counter is masked on S03 and S04. The title is cut v1's, a placeholder.
cd "$(dirname "$0")"; . ./cut_lib.sh; W="$A/05 Videos/Blender/_cold_open_cut_v2_segments"; mkdir -p "$W"; CO="$G/Cold open v1"; CV="$CO/Overlays v3"
ffmpeg -v error -y -i "$O/Veerappan_cold_open_cut_v1.mp4" -vf "select='eq(n,3100)',scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24" -frames:v 1 "$W/title_v1.png"
IDS=(s1 farm door walk record dimbam day bk1 road bk2 forest title)
( seg s1 480 "$C10/Plates/CH10_S01_descent-to-gajanur_plate_v3.mp4" "$CV/INTRO_S01_descent_dates_v3.mov" ) &
( seg farm 960 "$CO/INTRO_S02_gajanur_farm_push_v1.mp4" "$CV"/INTRO_S02_farm_{routes_v3,places_v4,locator_v1,dates_v3}.mov ) &
( seg door 360 "$CO/INTRO_S04_gajanur_lit_door_hold_v1.mp4"; still record 192 "$SHEETS/INTRO_S06_record-card_still_v1.png"; still title 120 "$W/title_v1.png" ) &
( seg walk 456 "$C10/Plates/CH10_S03_first-night-walk_plate_v3.mp4" "$V3"/CH10_S03_first-night-walk_{routes,places}_v3.mov "mask:$V3/CH10_S03_first-night-walk_dates_v3.mov" ) &
( seg dimbam 336 "$C10/Plates/CH10_S04_stf-at-dimbam_plate_v3.mp4" "$V3"/CH10_S04_stf-at-dimbam_{routes_v3,places_v4}.mov "mask:$V3/CH10_S04_stf-at-dimbam_dates_v3.mov" ) &
( for b in "bk0 108" "bk1 36" "bk2 72"; do set -- $b; ffmpeg -v error -y -f lavfi -i "color=0x070a0a:s=1920x1080:r=24" -frames:v $2 $ENC "$W/$1.mp4"; done
  seg day 108 "$W/bk0.mp4" "$CV/INTRO_S07_day-counter_dates_v3.mov"; seg road 60 "$CO/INTRO_S07_papparapatti_ambulance_road_v1.mp4" "$CV/INTRO_S07_road_dates_v3.mov"; seg forest 192 "$C10/Plates/CH10_S01_descent-to-gajanur_plate_v3.mp4" ) & wait
in=(); fc=""; t=0; k=0; prev=""; : > "$W/starts.txt"
for s in ${IDS[@]}; do n=$(count "$W/$s.mp4"); in+=(-i "$W/$s.mp4")
  if [ $k = 0 ]; then prev="[0]"; t=$n; echo "0 $s" >> "$W/starts.txt"; else o=$((t-12)); fc="$fc${prev}[$k]xfade=transition=fade:duration=0.5:offset=$(echo "scale=6;$o/24"|bc)[x$k];"; prev="[x$k]"; echo "$o $s" >> "$W/starts.txt"; t=$((o+n)); fi; k=$((k+1)); done
cat "$W/starts.txt"
ffmpeg -v error -y "${in[@]}" -filter_complex "$fc${prev}fade=in:st=0:d=0.5,setsar=1[o]" -map "[o]" $ENC -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" Veerappan_cold_open_cut_v2 $t
