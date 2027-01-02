#!/bin/bash
# Veerappan version 9 (PC, 2 Jan 2027): the 2 new maps as a picture (MP4) and see-through layers (ProRes 4444), one after the other.   bash render_veer_v9_maps.sh [all|count|delhi] [conc]
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion; export PATH="/c/Program Files/nodejs:$PATH"; G="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics"; W=${1:-all}; C=${2:-6}; B=out/bundle_v9
nice -n 10 npx remotion bundle --out-dir $B 2>&1 | tail -1
one(){ # composition, file, folder
  mkdir -p "$G/$3"; for l in plate dates routes places; do t=$(date +%s); if [ $l = plate ]; then o=$2_plate_$4.mp4; a="--codec=h264 --crf=12 --image-format=png"; else o=$2_${l}_$4.mov; a="--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png"; fi
  nice -n 10 npx remotion render $B $1-$l out/$o $a --concurrency=$C --log=error && cp out/$o "$G/$3/$o" && echo "$o $(( $(date +%s) - t )) s $(date +%H:%M:%S)" || echo "$o FAILED"; done; }
[ $W = delhi ] || one VEER-V9-CH06-Count-v1 CH06_S16_map-119-and-64 "CH06 v1/Maps" v1
[ $W = count ] || one VEER-V9-CH09-Delhi-v1 CH09_S01_map-krishna-in-delhi "CH09 v1/Maps" v1
