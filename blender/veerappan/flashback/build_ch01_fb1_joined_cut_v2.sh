#!/bin/bash
# CH01-FB1_joined_cut_v2 (PC, 23 Dec 2026): v1 with the user's rewind sound (option 5, the video recorder) and the soft join I-04 to I-05 at 1:03. Everything else = v1's pieces. Mac only.
cd "$(dirname "$0")"; . ../cut_lib.sh; B="$A/05 Videos/Blender"; W="$B/_CH01-FB1_joined_cut_v2_segments"; J1="$B/_CH01-FB1_joined_cut_v1_segments"; mkdir -p "$W"
V="$G/CH01 final v2/Overlays v3"; SND="$G/Flashback switch/For any cut/Sound options"; NAME=CH01-FB1_joined_cut_v2
seg I05 480 "$B/CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4" "$V/CH01_I05_city-night_soft-in_v1.mov" "$V"/CH01_I05_city-night_{places,dates}_v3.mov || exit 1
sed "s#$B/_CH01_review_cut_v1_segments/I05.mp4#$W/I05.mp4#" "$J1/list.txt" > "$W/list.txt"; [ "$(grep -c "$W/I05.mp4" "$W/list.txt")" = 1 ] || { echo "STOP: I05 not swapped"; exit 1; }
t=0; while IFS= read -r l; do p="${l#file \'}"; p="${p%\'}"; case "$p" in */IN.mp4) tin=$t;; */BACK.mp4) tback=$t;; esac; t=$((t+$(count "$p"))); done < "$W/list.txt"; echo "total $t, switch in $tin, back $tback"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$SND/SWITCH_rewind-long_sound_option5_vcr_v1.wav" -i "$SND/SWITCH_forward_sound_option5_vcr_v1.wav" -filter_complex \
 "[1]adelay=$((tin*2000))S:all=1[a];[2]adelay=$((tback*2000))S:all=1[b];[a][b]amix=2:normalize=0:duration=longest,apad=whole_len=$((t*2000)),atrim=end_sample=$((t*2000))[s]" \
 -map 0:v -map "[s]" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" $NAME $t
