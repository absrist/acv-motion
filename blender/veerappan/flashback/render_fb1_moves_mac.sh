#!/bin/bash
# FB1 camera-move shots on the Mac GPU, one Blender at a time (user, 2026-12-21: camera motion, subtle depth, subtle gloss).
# Waits until no other render_frames_mac.py Blender is running (the elephants, then the hut), then renders each shot's
# 384 frames (16 s) at 48 samples and encodes it with light grain. Safe to re-run: frames on disk are skipped, MP4s kept.
#   bash render_fb1_moves_mac.sh            (logs: renders/logs is not here; this writes to the scratch log path below)
cd "$(dirname "$0")"
BL=/Applications/Blender.app/Contents/MacOS/Blender
O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Flashback 1 v2"
LOG="${FB1_QLOG:-/tmp/fb1_moves_queue.log}"
SHOTS="fb1_dam_v2:FB1_S01_dam_anim_v2 fb1_village_v2:FB1_S05_village_anim_v2 fb1_tusks_v3:FB1_S07_tusks_anim_v3 fb1_checkpost_v2:FB1_S08_checkpost_anim_v2"
busy() { pgrep -f "render_frames_mac.py" | grep -v "^$$\$" >/dev/null; }
enc() {  # enc <frames dir> <out mp4>
  [ -f "$2" ] && return; [ "$(ls "$1" 2>/dev/null | grep -c '^f_.*\.png$')" -ge 384 ] || return
  ffmpeg -v error -y -framerate 24 -i "$1/f_%04d.png" \
    -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u" \
    -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$2" >> "$LOG" 2>&1 && echo "$(date '+%F %T') encoded $2" >> "$LOG"
}
# the elephants, then the hut (started by its own waiter) come first: wait until the hut's 384 frames are on disk
while busy || [ "$(ls "$O/FB1_S06_hideout_v3_frames" 2>/dev/null | grep -c '^f_.*\.png$')" -lt 384 ]; do
  enc "$O/FB1_S06a_elephants_anim_v2_frames" "$O/FB1_S06a_elephants_anim_v2.mp4"; sleep 120; done
enc "$O/FB1_S06a_elephants_anim_v2_frames" "$O/FB1_S06a_elephants_anim_v2.mp4"
enc "$O/FB1_S06_hideout_v3_frames" "$O/FB1_S06_hideout_v3_anim.mp4"
for pair in $SHOTS; do
  blend=${pair%%:*}; name=${pair##*:}; F="$O/${name}_frames"; mkdir -p "$F"
  while busy; do sleep 60; done
  echo "$(date '+%F %T') start $name" >> "$LOG"
  "$BL" -b "$blend.blend" --python render_frames_mac.py -- "$F/f_" 1 384 48 100 >> "$LOG" 2>&1
  n=$(ls "$F" | grep -c '^f_.*\.png$')
  echo "$(date '+%F %T') frames $name $n/384" >> "$LOG"
  enc "$F" "$O/$name.mp4"
done
echo "$(date '+%F %T') ALL DONE" >> "$LOG"
