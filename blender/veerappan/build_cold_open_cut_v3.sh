#!/bin/bash
# Veerappan_cold_open_cut_v3 (Mac, 27 Dec): cut v2 with the new ambulance road (INTRO_S07 v2, the truck along the road). All other parts are v2's own segments. Mac only.
cd "$(dirname "$0")"; . ./cut_lib.sh; W2="$A/05 Videos/Blender/_cold_open_cut_v2_segments"; W="$A/05 Videos/Blender/_cold_open_cut_v3_segments"; mkdir -p "$W"; CO="$G/Cold open v1"; CV="$CO/Overlays v3"
IDS=(s1 farm door walk record dimbam day bk1 road bk2 forest title)
seg road 60 "$CO/INTRO_S07_papparapatti_ambulance_road_v2.mp4" "$CV/INTRO_S07_road_dates_v3.mov" || exit 1
in=(); fc=""; t=0; k=0; prev=""; : > "$W/starts.txt"
for s in ${IDS[@]}; do p="$W2/$s.mp4"; [ $s = road ] && p="$W/road.mp4"; n=$(count "$p"); in+=(-i "$p")
  if [ $k = 0 ]; then prev="[0]"; t=$n; echo "0 $s" >> "$W/starts.txt"; else o=$((t-12)); fc="$fc${prev}[$k]xfade=transition=fade:duration=0.5:offset=$(echo "scale=6;$o/24"|bc)[x$k];"; prev="[x$k]"; echo "$o $s" >> "$W/starts.txt"; t=$((o+n)); fi; k=$((k+1)); done
cat "$W/starts.txt"
ffmpeg -v error -y "${in[@]}" -filter_complex "$fc${prev}fade=in:st=0:d=0.5,setsar=1[o]" -map "[o]" $ENC -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" Veerappan_cold_open_cut_v3 $t
