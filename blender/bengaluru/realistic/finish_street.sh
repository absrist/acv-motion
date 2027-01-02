#!/bin/bash
# 4.4 and 4.9: grade (hard side), light rain, number. finish_street.sh <folder with p_44_1.png ...> ; needs the hard LUT next to it or in the folder
set -e; R="$(cd "$(dirname "$0")" && pwd)"; cd "$1"; [ -f hard.cube ] || cp ../ACV_Bengaluru_hard_side_v1.cube hard.cube
fin(){ ffmpeg -v error -y -i p_$1.png -vf "lut3d=hard.cube,eq=gamma=${4:-1.0}" -pix_fmt rgb48be g_$1.png; bash "$R/rain_pc.sh" g_$1.png f_$1.png $2 $3 --rain-bright ${5:-0.45} --rain-amount ${6:-0.7} --wind 6 >/dev/null; }
for k in ${2:-44_1:-4:24 44_2:8:28 44_3:11.5:40 44_4:10.5:34 49_1:8.5:32 49_2:8.5:32 49_3:8.5:32}; do IFS=: read n p l <<< "$k"; [ -f p_$n.png ] && fin $n $p $l; done
[ -f f_44_3.png ] && python3 "$R/number_still.py" f_44_3.png n_44_3.png "ONE KILOMETRE OF ROAD" "900 vehicles" "BENGALURU, AVERAGE" "480" "DELHI"
[ -f f_44_4.png ] && python3 "$R/number_still.py" f_44_4.png n_44_4.png "NEARLY" "7 in 10" "ARE TWO-WHEELERS"
ls
