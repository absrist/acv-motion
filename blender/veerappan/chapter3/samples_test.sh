#!/bin/bash
# renders 24 frames at 96 and 64 samples from 3 of tonight's scenes, then measures them against the real 160 ones (samples_test.py). About 25 minutes.
cd "$(dirname "$0")"; V="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Chapter III v1"; S="$PWD/samples_test"; A=()
for x in court:ch03_s13_court_v5:CH03_S13_court_v2:180 lamplight:ch03_s02_verandah_v5:CH03_S02_verandah_v2:180 forest:ch03_s03_forest-road_v9:CH03_S03_forest-road_v2:228; do IFS=: read -r n bl cl f <<< "$x"
  for s in 96 64; do mkdir -p "$S/${n}_$s"; caffeinate -i blender -b -y "$bl.blend" --python ../flashback/render_frames_mac.py -- "$S/${n}_$s/f_" $f $((f+23)) $s 100 >> logs/samples_test.log 2>&1; done
  A+=("$n=$V/${cl}_frames,$S/${n}_96,$S/${n}_64,$f"); done
uv run --offline -q --with numpy --with opencv-python-headless python -I samples_test.py "$S/result" "${A[@]}"
