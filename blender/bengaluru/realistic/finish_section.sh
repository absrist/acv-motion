#!/bin/bash
# shot 7.3: grade (past = good side, now and deep = hard side), rain only above the ground, then the number
set -e; S=/private/tmp/claude-501/s/665838929554/scratchpad; R=~/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/realistic; cd $S/t/${FDIR:-full73}; cp -f ../ACV_Bengaluru_*_side_v1.cube .
for k in past:good now:hard deep:hard; do n=${k%%:*}; ffmpeg -v error -y -i p_$n.png -vf "lut3d=ACV_Bengaluru_${k##*:}_side_v1.cube" -pix_fmt rgb48be g_$n.png; done
ffmpeg -v error -y -i g_past.png -i p_past.png -filter_complex "[0]format=gbrp16le[a];[1]format=gbrp16le[b];[a][b]blend=all_expr='A*.45+B*.55',format=rgb48be" -frames:v 1 g2.png && mv g2.png g_past.png      # the good side at 45 %: at full strength the red soil turns orange
ffmpeg -v error -y -i g_deep.png -vf "eq=gamma=1.10" -pix_fmt rgb48be g2.png && mv g2.png g_deep.png
for n in past now; do
  bash $R/rain_pc.sh g_$n.png r_$n.png 1 35 --rain-bright 0.5 --rain-amount 0.8 --wind 6 --vig 0
  python3 - $n <<'PY'
import json, sys
t = sorted((p[0], p[1]) for p in json.load(open(f"p_{sys.argv[1]}_track.json"))); b = bytearray(); ys = []; j = 0
for x in range(1920):
    while j < len(t) - 2 and t[j + 1][0] < x: j += 1
    (a, c), (d, e) = t[j], t[j + 1]; ys.append(c + (e - c) * min(1, max(0, (x - a) / max(1e-6, d - a))))
for y in range(1080): b += bytes(max(0, min(255, int((q - y) * 64))) for q in ys)
open(f"m_{sys.argv[1]}.pgm", "wb").write(b"P5 1920 1080 255\n" + bytes(b))
PY
  ffmpeg -v error -y -i g_$n.png -i r_$n.png -i m_$n.pgm -filter_complex "[0]format=gbrp16le[a];[1]format=gbrp16le[b];[2]format=gray,format=gbrp,format=gbrp16le[m];[a][b][m]maskedmerge,vignette=PI/11,format=rgb48be" -frames:v 1 f_$n.png
done
ffmpeg -v error -y -i g_deep.png -vf "vignette=PI/11,format=rgb48be" -frames:v 1 f_deep.png
python3 $R/number_still.py f_deep.png n_deep.png "HOW DEEP SOME WELLS NOW GO" "1,500 feet" "DRAWN TO SCALE"
ffmpeg -v error -y -i f_past.png -i f_now.png -i n_deep.png -filter_complex "[0]scale=1280:-2[a];[1]scale=1280:-2[b];[2]scale=1280:-2[c];[a][b][c]vstack=3" -frames:v 1 -pix_fmt rgb24 -q:v 2 sheet.jpg
