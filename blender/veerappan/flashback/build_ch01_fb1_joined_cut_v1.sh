#!/bin/bash
# CH01-FB1_joined_cut_v1 (user, 22 Dec 2026: "Switch rewind thing looks perfect, lets apply it"): Chapter I, the film winds back, Flashback 1, back to I-09.
# 1080p, only the switch's sound. Cut points: 05 Videos/Graphics/Flashback switch/README.md. Frames at 24 fps, first frame = 0.
# Reuses the finished segments of CH01_review_cut_v1 and FB1_review_cut_v3/v4. Mac only.   bash build_ch01_fb1_joined_cut_v1.sh [A IN B C BACK D join]
A="$HOME/ACViO/Veerappan - The Man The Forest Hid"; B="$A/05 Videos/Blender"; G="$A/05 Videos/Graphics"; FB="$B/Flashback 1 v2"; V="$G/Flashback 1 v2/Overlays v3"
C1="$B/_CH01_review_cut_v1_segments"; W3="$FB/_review_cut_v3_segments"; W4="$FB/_review_cut_v4_segments"; W="$B/_CH01-FB1_joined_cut_v1_segments"; O="$A/10 Exports/Review Drafts"; mkdir -p "$W"
SW="$G/Flashback switch"; F1="$SW/Flashback 1"; ANY="$SW/For any cut"; M="$G/Flashback 1 v2/Full graphics/FB1_S09_killings-map"
I9="$B/CH01_I09_farm_night_v1/CH01_I09_farm_night_plate_v1.mp4"; Q9="$G/CH01 final v2/Overlays v3/CH01_I09_farm-question_v3.mov"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000"
seg() {  # seg <id> <first frame> <frames> <picture> [layers bottom to top]     the same first frame for the picture and its layers
  local id=$1 f0=$2 n=$3 i=0 in=() fc="" T; shift 3; T="trim=start_frame=$f0:end_frame=$((f0+n)),setpts=PTS-STARTPTS"
  for l in "$@"; do [ -f "$l" ] || { echo "STOP $id: missing $l"; return 1; }; in+=(-i "$l")
    if [ $i = 0 ]; then fc="[0]$T,scale=1920:1080[v0]"; else fc="$fc;[$i]$T[l$i];[v$((i-1))][l$i]overlay=eof_action=pass:format=auto[v$i]"; fi; i=$((i+1)); done
  ffmpeg -v error -y "${in[@]}" -filter_complex "$fc;[v$((i-1))]setsar=1[o]" -map "[o]" -frames:v $n $ENC "$W/$id.mp4" && echo "$id $(count "$W/$id.mp4") of $n"; }
count() { ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$1"; }
run() { case $1 in
  A) seg A 0 468 "$I9" "$Q9";;
  IN) seg IN 0 148 "$F1/SWITCH_FB1_in_picture_v1.mp4" "$F1/SWITCH_FB1_in_question_v1.mov" "$ANY/SWITCH_tape-lines_rewind-long_v1.mov" "$F1/SWITCH_FB1_in_counter_v1.mov";;
  B) seg B 42 342 "$FB/FB1_S01_dam_anim_v2.mp4" "$V/FB1_S01_dam_places_v3.mov" "$V/FB1_S01_dam_dates_v3.mov";;
  C) seg C 0 1040 "${M}_plate_v3.mp4" "${M}_places_v4.mov" "${M}_dates_v3.mov";;
  BACK) seg BACK 0 90 "$F1/SWITCH_FB1_back_picture_v1.mp4" "$F1/SWITCH_FB1_back_question_v1.mov" "$ANY/SWITCH_tape-lines_forward_v1.mov" "$F1/SWITCH_FB1_back_counter_v1.mov";;
  D) seg D 500 148 "$I9" "$Q9";;
  join) parts=("$C1"/{I01,I02,I03,I04,I05,I06a,I06b,I07,I08}.mp4 "$W/A.mp4" "$W/IN.mp4" "$W/B.mp4" "$W3/S02.mp4" "$W4/S03.mp4" "$W3/S04.mp4" "$W4/S05.mp4" "$W3/S06a.mp4" "$W4/S07.mp4" "$W3/S08.mp4" "$W4/S06.mp4" "$W/C.mp4" "$W/BACK.mp4" "$W/D.mp4")
     : > "$W/list.txt"; local t=0 tin=0 tback=0 n
     for p in "${parts[@]}"; do [ -f "$p" ] || { echo "STOP: missing $p"; exit 1; }; echo "file '$p'" >> "$W/list.txt"; n=$(count "$p")
       [ "$p" = "$W/IN.mp4" ] && tin=$t; [ "$p" = "$W/BACK.mp4" ] && tback=$t; echo "$t $n $(basename "$p")"; t=$((t+n)); done
     echo "total $t, switch in at $tin, back at $tback"; [ -f "$O/CH01-FB1_joined_cut_v1.mp4" ] && { echo "STOP: the cut exists already"; exit 1; }
     ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$ANY/SWITCH_rewind-long_sound_v1.wav" -i "$ANY/SWITCH_forward_sound_v1.wav" -filter_complex \
       "[1]adelay=$((tin*2000))S:all=1[a];[2]adelay=$((tback*2000))S:all=1[b];[a][b]amix=2:normalize=0:duration=longest,apad=whole_len=$((t*2000)),atrim=end_sample=$((t*2000))[s]" \
       -map 0:v -map "[s]" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$O/_tmp_joined_v1.mp4" && [ "$(count "$O/_tmp_joined_v1.mp4")" = "$t" ] && mv -n "$O/_tmp_joined_v1.mp4" "$O/CH01-FB1_joined_cut_v1.mp4" && echo "ALL OK $(date '+%F %T')";;
esac; }
for s in ${@:-A IN B C BACK D join}; do run $s || exit 1; done
