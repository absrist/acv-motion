#!/bin/bash
# v2 (24 Dec 2026): colours are rounded, not cut off. v1 came out half a level lower in Y, U and V than the clip it follows (a faint green step at the join); v1 is no longer used.
# a hold from a few looping frames, with a slow push that moves in parts of a pixel (zoompan jumps whole pixels); starts and ends at rest; grain comes after the loop
#   bash hold_push_v2.sh <frames prefix> <first> <how many> <seconds> <zoom end> <centre x> <centre y> <out.mp4>      1080p, 24 fps
n=$(( $4 * 24 )); z="(1+($5-1)*(0.5-0.5*cos(PI*min(on/($n-1)\,1))))"
l="($6-$6/$z)"; r="($6+(W-$6)/$z)"; t="($7-$7/$z)"; b="($7+(H-$7)/$z)"; q="flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp"
ffmpeg -v error -n -framerate 24 -start_number "$2" -i "$1%04d.png" -vf "trim=end_frame=$3,loop=loop=-1:size=$3,setpts=N/24/TB,scale=out_color_matrix=bt709:out_range=tv:$q,format=yuv444p,perspective=x0=$l:y0=$t:x1=$r:y1=$t:x2=$l:y2=$b:x3=$r:y3=$b:interpolation=cubic:sense=source:eval=frame,scale=$q,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" \
  -frames:v $n -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 14 -tune grain -preset slow -threads 6 -movflags +faststart "$8"
