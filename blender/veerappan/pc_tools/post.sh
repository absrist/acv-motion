#!/bin/bash
# post.sh NAME FRAMES (28 Dec): a night shot of the farm needs its 2 tones and its rain after Blender. Runs only when renders/final/NAME.post exists (its text = the options of figures/farm_people_post_v1.py). The raw pictures go to NAME_raw, the finished ones take their place in NAME_frames, so checking, encoding and the 10-bit master work as always. Safe to start again after a power cut
V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=${R:-$V/renders}; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; n=$1; N=$2; P=${P:-$V/renders/final/$n.post}
[ -f "$P" ] || exit 0
[ -d "$R/${n}_raw" ] && { echo "$n: rain and tones are in"; exit 0; }
c=$(ls $R/${n}_frames | grep -c png); [ "$c" = "$N" ] || { echo "$n: only $c of $N"; exit 1; }
nice -n 10 "$PY" -I $V/figures/farm_people_post_v1.py $R/${n}_frames $R/${n}_post $(cat "$P" | tr -d '\r') --first 1 --last $N --workers 8 || { echo "$n: post failed"; exit 1; }
g=$(ls $R/${n}_post | grep -c png); [ "$g" = "$N" ] || { echo "$n: post made $g of $N"; exit 1; }
mv $R/${n}_frames $R/${n}_raw && mv $R/${n}_post $R/${n}_frames && echo "$n: rain and tones done, $g pictures"
