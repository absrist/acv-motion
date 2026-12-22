#!/bin/bash
# I-10 the rewind (user's yes for one render, via the PC, 22 Dec 2026). First a quick half-size preview, then the full plate; both with the year on top.
# Stopped? Run it again: finished frames are skipped.   bash run_i10_rewind_mac.sh
cd "$(dirname "$0")"; B=$(ls /Applications/Blender*.app/Contents/MacOS/Blender | head -1)
O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH01_I10_rewind_v1"; P="$O/_preview_frames"; mkdir -p "$O/frames" "$P"
DATES="$O/CH01_I10_rewind_dates_v1.mov"; SRC=../../../hf-veerappan/ch01-i10-ov/CH01_I10_rewind_overlay_v1/renders/CH01_I10_rewind_overlay_v1.mov
C="-r 24 -an -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart"
VF="scale=out_color_matrix=bt709:out_range=tv,setsar=1"
[ -f "$DATES" ] || ffmpeg -v error -y -i "$SRC" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8 -qscale:v 6 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$DATES"
n() { find "$1" -name 'f_*.png' -size +0 | wc -l | tr -d ' '; }
echo "preview start $(date '+%T')"
[ "$(n "$P")" = 408 ] || "$B" -b i10_rewind_v1.blend --python-expr "import bpy; r=bpy.context.scene.render; r.resolution_percentage=50; bpy.context.scene.cycles.adaptive_threshold=0.03" --python render_metal.py -- "$P/f_" all 32 > "$O/_preview.log" 2>&1
[ "$(n "$P")" = 408 ] || { echo "STOP: preview has $(n "$P") of 408"; exit 1; }
ffmpeg -v error -y -framerate 24 -i "$P/f_%04d.png" -i "$DATES" -filter_complex "[1]scale=960:540[d];[0][d]overlay=format=auto,$VF" -frames:v 408 -c:v libx264 -crf 17 $C "$O/CH01_I10_rewind_quick-preview_540p.mp4"
echo "preview done $(date '+%T')"
[ "$(n "$O/frames")" = 408 ] || "$B" -b i10_rewind_v1.blend --python render_metal.py -- "$O/frames/f_" all 96 > "$O/_full.log" 2>&1
[ "$(n "$O/frames")" = 408 ] || { echo "STOP: full has $(n "$O/frames") of 408"; exit 1; }
ffmpeg -v error -y -framerate 24 -i "$O/frames/f_%04d.png" -vf "$VF" -c:v libx264 -crf 12 -preset slow $C "$O/CH01_I10_rewind_plate_v1.mp4"
ffmpeg -v error -y -framerate 24 -i "$O/frames/f_%04d.png" -i "$DATES" -filter_complex "[0][1]overlay=format=auto,$VF" -frames:v 408 -c:v libx264 -crf 18 $C "$O/CH01_I10_rewind_preview_v1.mp4"
echo "ALL DONE $(date '+%T')"
