#!/bin/bash
# small.sh <in> <out> <video kbps>
L=$(mktemp -u ./2passXXXX)
nice -n 10 ffmpeg -v error -y -i "$1" -c:v libx264 -preset slow -b:v $3k -pass 1 -passlogfile $L -an -f null - && nice -n 10 ffmpeg -v error -y -i "$1" -c:v libx264 -preset slow -b:v $3k -maxrate $(($3*4))k -bufsize $(($3*6))k -pass 2 -passlogfile $L -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$2"; rm -f $L*; ls -l "$2"
