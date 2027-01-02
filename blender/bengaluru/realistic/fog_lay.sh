#!/bin/bash
# fog_lay.sh <picture.png> <picture_fog.png> <out.png> [colour of the night air, 30384A] [share of the lamps' light in it, .55]: lays the haze of mac_views.py over the picture; near lamps the haze takes their colour.
W=$(ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x "$1"); C=${4:-30384A}; K=${5:-.55}; s=$(( ${W%x*} / 32 ))
ffmpeg -v error -y -i "$1" -i "$2" -f lavfi -i "color=0x$C:s=$W" -filter_complex "[0:v]format=gbrp16le,split[a][b];[b]gblur=sigma=$s,colorchannelmixer=rr=$K:gg=$K:bb=$K[g];[2:v]format=gbrp16le[c];[c][g]blend=all_mode=addition[f];[1:v]format=gray16le,format=gbrp16le[m];[a][f][m]maskedmerge" -frames:v 1 -pix_fmt rgb48be "$3"
