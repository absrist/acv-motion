#!/bin/bash
# 4.4 and 4.9: grade, rain, numbers. finish_street.sh <folder with p_44_1.png ...> ["name:pitch:lens:grade strength:rain near the lens:rain amount:gamma:saturation:bloom ..."]
# From the air: half the hard grade (at full strength the house colours wash out) and few drops near the lens. On the road: the full grade and normal rain.
set -e; R="$(cd "$(dirname "$0")" && pwd)"; cd "$1"; [ -f hard.cube ] || cp ../ACV_Bengaluru_hard_side_v1.cube hard.cube
for k in ${2:-44_1:-3:24:1:1:.7 44_2:8:28:.35:.2:.6:.88:1.15:.06 44_3:11.5:40:.35:.1:.5:.86:1.15:.06 44_4:10.5:34:.35:.2:.6:.88:1.15:.06 49_1:8.5:32:.35:.2:.6:.88:1.15:.06 49_2:8.5:32:.35:.2:.6:.88:1.15:.06 49_3:8.5:32:.35:.2:.6:.88:1.15:.06}; do
  IFS=: read n p l g near am gm st bl <<< "$k"; [ -f p_$n.png ] || continue
  ffmpeg -v error -y -i p_$n.png -filter_complex "[0]format=gbrp16le,split[a][b];[b]lut3d=hard.cube,format=gbrp16le[c];[c][a]blend=all_expr='A*$g+B*(1-$g)',eq=gamma=${gm:-1}:saturation=${st:-1},format=rgb48be" -frames:v 1 g_$n.png
  bash "$R/rain_pc.sh" g_$n.png f_$n.png $p $l --rain-bright 0.4 --rain-amount $am --rain-near $near --wind 6 --bloom ${bl:-0.2} >/dev/null
done
if [ -f f_44_3.png ]; then python3 "$R/number_still.py" f_44_3.png n_44_3.png "ONE KILOMETRE OF ROAD" "900 vehicles" "BENGALURU, AVERAGE" "480" "DELHI"; fi
if [ -f f_44_4.png ]; then python3 "$R/number_still.py" f_44_4.png n_44_4.png "NEARLY" "7 in 10" "ARE TWO-WHEELERS"; fi
