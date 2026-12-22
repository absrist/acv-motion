#!/bin/bash
# FB1_review_cut_v3 (user, 22 Dec 2026): shot-list order, the six new camera-move clips + overlays + S09 killings map, picture only.
# S07/S08 get their grade here (user: fix in colour grading, no re-render). Mac only.
#   bash build_fb1_review_cut_v3.sh [all|S01|S02|...|S09|join]
cd "$(dirname "$0")"
A="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos"; B="$A/Blender/Flashback 1 v2"; V="$A/Graphics/Flashback 1 v2/Overlays"
W="$B/_review_cut_v3_segments"; GR="$W/grade"; mkdir -p "$GR"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000"
seg() {  # seg <id> <clip> <overlay or -> <frames> <start s> [plate filters]
  local ff="${6:-null}"
  if [ "$3" = - ]; then ffmpeg -v error -y -ss $5 -i "$2" -vf "$ff,scale=1920:1080,setsar=1" -frames:v $4 $ENC "$W/$1.mp4"
  else ffmpeg -v error -y -ss $5 -i "$2" -ss $5 -i "$3" -filter_complex "[0]${ff}[p];[p][1]overlay=eof_action=pass:format=auto,setsar=1" -frames:v $4 $ENC "$W/$1.mp4"; fi && echo "$1 ok"
}
s07() { [ -f "$GR/tusks_ground.cube" ] || uv run --quiet --with numpy --with pillow python -I fb1_grade_v3.py "$GR"
  ( cd "$GR" && ffmpeg -v error -y -i "$B/FB1_S07_tusks_anim_v3.mp4" -loop 1 -framerate 24 -i tusks_mask.png -i "$V/FB1_S07_tusks_overlay_v1.mov" -filter_complex \
    "[0]format=gbrp,split=2[o][a];[a]lut3d=tusks_ground.cube[g];[1]format=gbrp[m];[o][g][m]maskedmerge[p];[p][2]overlay=eof_action=pass:format=auto,setsar=1" -frames:v 384 $ENC "$W/S07.mp4" ) && echo "S07 ok"; }
run() { case $1 in
  S01) seg S01 "$B/FB1_S01_dam_anim_v2.mp4" "$V/FB1_S01_dam_anim_v2_overlay_v1.mov" 384 0;;
  S02) seg S02 "$B/FB1_S02_forest_push_twotone_v1.mp4" - 240 1;;
  S03) seg S03 "$B/FB1_S03_zoom_gopinatham_twotone_v1.mp4" "$V/FB1_S03_zoom_gopinatham_overlay_v1.mov" 120 0;;
  S04) seg S04 "$B/FB1_S04_kaveri_gorge_twotone_v1.mp4" - 240 1;;
  S05) seg S05 "$B/FB1_S05_village_anim_v2.mp4" "$V/FB1_S05_gopinatham_dusk_overlay_v1.mov" 384 0;;
  S06a) seg S06a "$B/FB1_S06a_elephants_anim_v2.mp4" - 384 0;;
  S07) s07;;
  S08) seg S08 "$B/FB1_S08_checkpost_anim_v2.mp4" - 384 0 "eq=gamma='1.10+0.26*clip((t-5)/9,0,1)':brightness='-0.006-0.016*clip((t-5)/9,0,1)':eval=frame";;
  S06) seg S06 "$B/FB1_S06_hideout_v3_anim.mp4" "$V/FB1_S06_sandalwood_hideout_overlay_v1.mov" 384 0;;
  S09) seg S09 "$A/Graphics/Flashback 1 v2/Full graphics/FB1_S09_killings-map_v1.mp4" - 1200 0;;
  join) for s in S01 S02 S03 S04 S05 S06a S07 S08 S06 S09; do [ -f "$W/$s.mp4" ] || { echo "missing $s"; exit 1; }; echo "file '$s.mp4'"; done > "$W/list.txt"
     ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$B/FB1_review_cut_v3.mp4" && echo joined;;
esac; }
if [ "${1:-all}" = all ]; then for s in S01 S02 S03 S04 S05 S06a S07 S08 S06 S09 join; do run $s; done; else for s in "$@"; do run $s; done; fi
