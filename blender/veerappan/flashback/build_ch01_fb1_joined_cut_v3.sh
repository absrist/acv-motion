#!/bin/bash
# CH01-FB1_joined_cut_v3 (PC, 24 Dec 2026): v2 with the new dam reveal (S01 v5, 24 s, from frame 42), the new switch picture v2 with the place label
# running over its last 42 frames (label frame 0 on switch frame 106), and the half green village (S05 v3) and elephants (S06a v3). All else = v2's pieces. Mac only.
cd "$(dirname "$0")"; . ../cut_lib.sh; B="$A/05 Videos/Blender"; W="$B/_CH01-FB1_joined_cut_v3_segments"; W2="$B/_CH01-FB1_joined_cut_v2_segments"; J1="$B/_CH01-FB1_joined_cut_v1_segments"; mkdir -p "$W"
FB="$B/Flashback 1 v2"; V="$G/Flashback 1 v2/Overlays v3"; SW="$G/Flashback switch"; F1="$SW/Flashback 1"; ANY="$SW/For any cut"; SND="$ANY/Sound options"; NAME=CH01-FB1_joined_cut_v3
P="$V/FB1_S01_dam-reveal_places_v5.mov"; D="$V/FB1_S01_dam-reveal_dates_v5.mov"; S1="$FB/FB1_S01_dam-reveal_v5.mp4"
for f in "$P" "$D" "$S1" "$F1/SWITCH_FB1_in_picture_v2.mp4" "$F1/SWITCH_FB1_in_question_v1.mov" "$ANY/SWITCH_tape-lines_rewind-long_v1.mov" "$F1/SWITCH_FB1_in_counter_v1.mov"; do [ -f "$f" ] || { echo "STOP: missing $f"; exit 1; }; done
[ -f "$O/$NAME.mp4" ] && { echo "STOP: $NAME exists"; exit 1; }
# switch in: picture, place label from frame 106, question, tape lines, counter
[ -f "$W/IN.mp4" ] || { ffmpeg -v error -y -i "$F1/SWITCH_FB1_in_picture_v2.mp4" -i "$P" -i "$F1/SWITCH_FB1_in_question_v1.mov" -i "$ANY/SWITCH_tape-lines_rewind-long_v1.mov" -i "$F1/SWITCH_FB1_in_counter_v1.mov" -filter_complex \
 "[0]scale=1920:1080[v0];[1]trim=end_frame=42,setpts=PTS-STARTPTS+106/24/TB[p];[v0][p]overlay=eof_action=pass:format=auto[v1];[v1][2]overlay=eof_action=pass:format=auto[v2];[v2][3]overlay=eof_action=pass:format=auto[v3];[v3][4]overlay=eof_action=pass:format=auto,setsar=1[o]" \
 -map "[o]" -frames:v 148 $ENC "$W/IN.tmp.mp4" && mv "$W/IN.tmp.mp4" "$W/IN.mp4" && echo "IN $(count "$W/IN.mp4") of 148"; } || exit 1
# S01 from frame 42 to its end, places then dates
T="trim=start_frame=42:end_frame=576,setpts=PTS-STARTPTS"
[ -f "$W/B.mp4" ] || { ffmpeg -v error -y -i "$S1" -i "$P" -i "$D" -filter_complex "[0]$T,scale=1920:1080[v0];[1]$T[p];[2]$T[d];[v0][p]overlay=eof_action=pass:format=auto[v1];[v1][d]overlay=eof_action=pass:format=auto,setsar=1[o]" \
 -map "[o]" -frames:v 534 $ENC "$W/B.tmp.mp4" && mv "$W/B.tmp.mp4" "$W/B.mp4" && echo "B $(count "$W/B.mp4") of 534"; } || exit 1
[ -f "$W/S05.mp4" ] || seg S05 384 "$FB/FB1_S05_village_anim_v3.mp4" "$V/FB1_S05_gopinatham-dusk_dates_v3.mov" || exit 1
[ -f "$W/S06a.mp4" ] || seg S06a 384 "$FB/FB1_S06a_elephants_anim_v3.mp4" || exit 1
sed -E "s#^file '.*/_CH01-FB1_joined_cut_v1_segments/(IN|B)\.mp4'#file '$W/\1.mp4'#; s#^file '.*/_review_cut_v[34]_segments/(S05|S06a)\.mp4'#file '$W/\1.mp4'#" "$W2/list.txt" > "$W/list.txt"
[ "$(grep -c "$W/" "$W/list.txt")" = 4 ] && [ "$(wc -l < "$W/list.txt")" = "$(wc -l < "$W2/list.txt")" ] || { echo "STOP: 4 pieces should be swapped"; exit 1; }
t=0; while IFS= read -r l; do p="${l#file \'}"; p="${p%\'}"; case "$p" in */IN.mp4) tin=$t;; */BACK.mp4) tback=$t;; esac; n=$(count "$p"); echo "$t $n $(basename "$p")"; t=$((t+n)); done < "$W/list.txt"; echo "total $t, switch in $tin, back $tback"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$SND/SWITCH_rewind-long_sound_option5_vcr_v1.wav" -i "$SND/SWITCH_forward_sound_option5_vcr_v1.wav" -filter_complex \
 "[1]adelay=$((tin*2000))S:all=1[a];[2]adelay=$((tback*2000))S:all=1[b];[a][b]amix=2:normalize=0:duration=longest,apad=whole_len=$((t*2000)),atrim=end_sample=$((t*2000))[s]" \
 -map 0:v -map "[s]" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" $NAME $t
