#!/bin/bash
# PC lane for the FB1 camera-move shots (2026-12-21): the last two shots of the Mac's queue (render_fb1_moves_mac.sh),
# checkpost then tusks, on the PC GPU (OptiX) while the Mac's GPU works through elephants, hut, dam and village.
# Same settings as the Mac (384 frames, 48 samples, 100 %) and the same encode. Frames go straight to S:, so the Mac's
# acvio_pull brings them over (its render_frames_mac.py then skips every frame already there).
# Safe to re-run: frames on disk are skipped, MP4s kept.   bash render_fb1_pc_lane.sh
cd "$(dirname "$0")"
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe
O="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Flashback 1 v2"
LOG=renders/logs/fb1_pc_lane.log; mkdir -p renders/logs
SHOTS="${FB1_PC_SHOTS:-fb1_checkpost_v2:FB1_S08_checkpost_anim_v2 fb1_tusks_v3:FB1_S07_tusks_anim_v3}"
for pair in $SHOTS; do
  blend=${pair%%:*}; name=${pair##*:}; F="$O/${name}_frames"; mkdir -p "$F"
  echo "$(date '+%F %T') start $name" >> "$LOG"
  "$BL" -b "$blend.blend" --python render_frames_pc.py -- "$F/f_" 1 384 48 100 >> "renders/logs/${name}_pc.log" 2>&1
  n=$(ls "$F" | grep -c '^f_.*\.png$')
  echo "$(date '+%F %T') frames $name $n/384" >> "$LOG"
  if [ "$n" -ge 384 ] && [ ! -f "$O/$name.mp4" ]; then
    "$FF" -v error -y -framerate 24 -i "$F/f_%04d.png" \
      -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u" \
      -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$O/$name.mp4" >> "$LOG" 2>&1 \
      && echo "$(date '+%F %T') encoded $name.mp4" >> "$LOG"
  fi
done
echo "$(date '+%F %T') PC LANE DONE" >> "$LOG"
