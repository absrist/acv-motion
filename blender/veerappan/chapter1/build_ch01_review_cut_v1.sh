#!/bin/bash
# CH01_review_cut_v1 (PC's list, 22 Dec 2026): Chapter I, I-01 to I-09, picture only, 1080p, no sound, for the user's notes on I-02 I-06 I-07 I-08 I-09.
# Lengths from 00 Film Bible/Shot List.md. Layers v3 bottom to top: routes, places, counter, dates. I-09: the question alone is one layer (caret fixed).
# Needs render_layers_v3.py ch01 maps news. Mac only.   bash build_ch01_review_cut_v1.sh [I01 ... join]
A="$HOME/ACViO/Veerappan - The Man The Forest Hid"; B="$A/05 Videos/Blender"; G="$A/05 Videos/Graphics/CH01 final v2"; V="$G/Overlays v3"
W="$B/_CH01_review_cut_v1_segments"; O="$A/10 Exports/Review Drafts"; mkdir -p "$W" "$O"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000"
seg() {  # seg <id> <plate> <start s> <frames> [layers bottom to top]
  local id=$1 p="$2" ss=$3 n=$4; shift 4; local in=(-ss $ss -i "$p") fc="[0]scale=1920:1080[v0]" i=0
  for l in "$@"; do [ -f "$l" ] || { echo "STOP $id: missing $l"; return 1; }; in+=(-i "$l"); fc="$fc;[v$i][$((i+1))]overlay=eof_action=pass:format=auto[v$((i+1))]"; i=$((i+1)); done
  ffmpeg -v error -y "${in[@]}" -filter_complex "$fc;[v$i]setsar=1[o]" -map "[o]" -frames:v $n $ENC "$W/$id.mp4" && echo "$id $(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$W/$id.mp4") of $n"; }
run() { case $1 in
  I01) seg I01 "$B/CH01_I01_opener_v1/CH01_I01_opener_v1.mp4" 1 144;;
  I02) seg I02 "$B/CH01_I02_farm_from_above_v1/CH01_I02_farm_from_above_plate_v1.mp4" 0 864 "$V"/CH01_I02_farm-from-above_{routes_v3,places_v4,dates_v3}.mov;;
  I03) seg I03 "$B/CH01_I03_cassette_v3/CH01_I03_cassette_v3.mp4" 0 240;;
  I04) seg I04 "$B/CH01_I04_night_drive_v1/CH01_I04_night_drive_plate_v1.mp4" 0 264 "$V"/CH01_I04_night-drive_{routes,places,dates}_v3.mov;;
  I05) seg I05 "$B/CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4" 0 480 "$V"/CH01_I05_city-night_{places,dates}_v3.mov;;
  I06a) seg I06a "$G/I06/CH01_I06_news_v2.mp4" 0 240;;
  I06b) seg I06b "$G/I06/CH01_I06_chennai-map_plate_v3.mp4" 0 384 "$G/I06"/CH01_I06_chennai-map_{routes,places,dates}_v3.mov;;
  I07) seg I07 "$G/I07/CH01_I07_riots_news_v3.mp4" 0 1128;;
  I08) seg I08 "$B/CH01_I08_talavadi_v1/CH01_I08_talavadi_plate_v1.mp4" 0 528 "$V"/CH01_I08_talavadi_{places,dates}_v3.mov;;
  I09) seg I09 "$B/CH01_I09_farm_night_v1/CH01_I09_farm_night_plate_v1.mp4" 0 648 "$V/CH01_I09_farm-question_v3.mov";;
  join) : > "$W/list.txt"; for s in I01 I02 I03 I04 I05 I06a I06b I07 I08 I09; do [ -f "$W/$s.mp4" ] || { echo "STOP: missing $s"; exit 1; }; echo "file '$W/$s.mp4'" >> "$W/list.txt"; done
     ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$O/_tmp_ch01_v1.mp4" && mv -n "$O/_tmp_ch01_v1.mp4" "$O/CH01_review_cut_v1.mp4" && echo "ALL OK $(date '+%F %T')";;
esac; }
for s in ${@:-I01 I02 I03 I04 I05 I06a I06b I07 I08 I09 join}; do run $s; done
