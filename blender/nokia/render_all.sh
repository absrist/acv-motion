#!/bin/bash
# Render the three Nokia diorama shots, full size, each scene in its own Blender run (animation needs it current).
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
OUT="S:/ACViO/Reels/Nokia - The Phone Left/Blender"
cd "$(dirname "$0")"
for s in NK_factory NK_mill NK_tower; do
  start=$(date +%s)
  "$B" -b nokia_scenes_v1.blend -S "$s" --python ../render_setup.py -a -- "$OUT/frames_$s" > "render_$s.log" 2>&1
  echo "$s done in $(( $(date +%s) - start )) s, $(ls "$OUT/frames_$s" | wc -l) frames"
done
