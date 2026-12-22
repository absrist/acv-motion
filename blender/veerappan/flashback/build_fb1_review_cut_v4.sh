#!/bin/bash
# FB1_review_cut_v4 (user, 22 Dec 2026): hut v4 (no leaf sprigs in front of the right pile), killings map v3 in layers (no "accounts
# differ", lit towns, plain borders), every overlay from Overlays v3. S02 S04 S06a S08 = cut v3's own segments (no overlay on them).
# S07 keeps its grade from v3. Needs: render_layers_v3.py fb1. Mac only.   bash build_fb1_review_cut_v4.sh [S01 ... join]
cd "$(dirname "$0")"
A="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos"; B="$A/Blender/Flashback 1 v2"; G="$A/Graphics/Flashback 1 v2"; V="$G/Overlays v3"; M="$G/Full graphics/FB1_S09_killings-map"
W3="$B/_review_cut_v3_segments"; W="$B/_review_cut_v4_segments"; GR="$W3/grade"; mkdir -p "$W"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000"
seg() {  # seg <id> <plate> <frames> <layer> [layer]     bottom to top
  local id=$1 p="$2" n=$3; shift 3; local in=(-i "$p") fc="[0]scale=1920:1080[v0]" i=0
  for l in "$@"; do in+=(-i "$l"); fc="$fc;[v$i][$((i+1))]overlay=eof_action=pass:format=auto[v$((i+1))]"; i=$((i+1)); done
  ffmpeg -v error -y "${in[@]}" -filter_complex "$fc;[v$i]setsar=1[o]" -map "[o]" -frames:v $n $ENC "$W/$id.mp4" && echo "$id ok"; }
run() { case $1 in
  S01) seg S01 "$B/FB1_S01_dam_anim_v2.mp4" 384 "$V/FB1_S01_dam_places_v3.mov" "$V/FB1_S01_dam_dates_v3.mov";;
  S03) seg S03 "$B/FB1_S03_zoom_gopinatham_twotone_v1.mp4" 120 "$V/FB1_S03_zoom-gopinatham_places_v3.mov";;
  S05) seg S05 "$B/FB1_S05_village_anim_v2.mp4" 384 "$V/FB1_S05_gopinatham-dusk_dates_v3.mov";;
  S07) ( cd "$GR" && ffmpeg -v error -y -i "$B/FB1_S07_tusks_anim_v3.mp4" -loop 1 -framerate 24 -i tusks_mask.png -i "$V/FB1_S07_tusks_counter_v3.mov" -filter_complex \
    "[0]format=gbrp,split=2[o][a];[a]lut3d=tusks_ground.cube[g];[1]format=gbrp[m];[o][g][m]maskedmerge[p];[p][2]overlay=eof_action=pass:format=auto,setsar=1" -frames:v 384 $ENC "$W/S07.mp4" ) && echo "S07 ok";;
  S06) seg S06 "$B/FB1_S06_hideout_v4_anim.mp4" 384 "$V/FB1_S06_sandalwood-hideout_counter_v3.mov";;
  S09) seg S09 "${M}_plate_v3.mp4" 1200 "${M}_places_v3.mov" "${M}_dates_v3.mov";;
  join) : > "$W/list.txt"; for s in S01 S02 S03 S04 S05 S06a S07 S08 S06 S09; do p="$W/$s.mp4"; case $s in S02|S04|S06a|S08) p="$W3/$s.mp4";; esac
      [ -f "$p" ] || { echo "STOP: missing $s"; exit 1; }; echo "file '$p'" >> "$W/list.txt"; done
     ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$B/_tmp_cut_v4.mp4" && mv -n "$B/_tmp_cut_v4.mp4" "$B/FB1_review_cut_v4.mp4" && echo "ALL OK $(date '+%F %T')";;
esac; }
for s in ${@:-S01 S03 S05 S07 S06 S09 join}; do run $s; done
