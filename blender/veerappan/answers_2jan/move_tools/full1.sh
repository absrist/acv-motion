#!/bin/bash
# full1.sh "FINALNAME frame" ... : 1 picture in full size with the card, 40 samples, from the packed final file -> S/mv/full/NAME_frame.png ; 2 at a time
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export VEER_GPU=1 VEER_BLUR=.5 VEER_NOISE=.05 VEER_GPUDENOISE=1
one(){ rm -f $S/mv/full/$1_$(printf %04d $2).png; t=$(date +%s); "$B" -b $V/renders/final/$1.blend -y --python $V/flashback/render_frames_pc.py -- $S/mv/full/$1_ $2 $2 ${3:-40} 100 1 < /dev/null > $S/mv/log/full_$1_$2.txt 2>&1; echo "$1 $2: $(ls $S/mv/full | grep -c "^$1") picture, $(( $(date +%s) - t )) s with the start"; }
i=0; for q in "$@"; do one $q & i=$((i+1)); [ $((i % 2)) = 0 ] && wait; done; wait
