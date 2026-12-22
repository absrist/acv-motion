#!/bin/bash
# FB1_review_cut_v4 (user, 22 Dec 2026, on cut v3: "The video looks good, just need a few changes"). Mac only.
# New: S06 hut without the two leaf sprigs (frames 1-210 re-rendered at 48 samples = what v3 really used, 211-384 copied from v3)
# and S09 killings map v2. The other eight segments (S07/S08 grade included) are v3's own files. Safe to re-run.
cd "$(dirname "$0")"
A="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos"; B="$A/Blender/Flashback 1 v2"; V="$A/Graphics/Flashback 1 v2"
W3="$B/_review_cut_v3_segments"; W="$B/_review_cut_v4_segments"; F3="$B/FB1_S06_hideout_v3_frames"; F="$B/FB1_S06_hideout_v4_frames"; mkdir -p "$W" "$F"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000"
/Applications/Blender.app/Contents/MacOS/Blender -b fb1_hideout_v4.blend --python render_frames_mac.py -- "$F/f_" 1 210 48 100 | grep -E "^FRAME|Error"
for i in $(seq 211 384); do n=$(printf 'f_%04d.png' $i); [ -f "$F/$n" ] || cp "$F3/$n" "$F/$n"; done
c=$(find "$F" -name 'f_*.png' -size +0 | wc -l | tr -d ' '); [ "$c" = 384 ] || { echo "STOP: $c/384 frames"; exit 1; }
H="$B/FB1_S06_hideout_v4_anim.mp4"
[ -f "$H" ] || { ffmpeg -v error -y -framerate 24 -i "$F/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u" \
  -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$B/_tmp_hut_v4.mp4" && mv "$B/_tmp_hut_v4.mp4" "$H"; } || { echo "STOP: hut encode"; exit 1; }
ffmpeg -v error -y -i "$H" -i "$V/Overlays/FB1_S06_sandalwood_hideout_overlay_v1.mov" -filter_complex "[0][1]overlay=eof_action=pass:format=auto,setsar=1" -frames:v 384 $ENC "$W/S06.mp4" && echo "S06 ok"
ffmpeg -v error -y -i "$V/Full graphics/FB1_S09_killings-map_v2.mp4" -vf "scale=1920:1080,setsar=1" -frames:v 1200 $ENC "$W/S09.mp4" && echo "S09 ok"
for s in S01 S02 S03 S04 S05 S06a S07 S08 S06 S09; do p="$W3/$s.mp4"; case $s in S06|S09) p="$W/$s.mp4";; esac; [ -f "$p" ] || { echo "STOP: missing $s"; exit 1; }; echo "file '$p'"; done > "$W/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$B/_tmp_cut_v4.mp4" && mv "$B/_tmp_cut_v4.mp4" "$B/FB1_review_cut_v4.mp4" && echo "ALL OK $(date '+%F %T')"
