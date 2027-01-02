#!/bin/bash
# pvall.sh PARALLEL "SHORT FRAMES" ... : moving previews of several scenes with the card, every 2nd picture, 33 %, 16 samples
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; P=$1; shift
for q in "$@"; do echo "$q"; done | xargs -P $P -I{} bash -c 'set -- {}; GPU=1 bash C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/mv/pv.sh $1 $2 4 33 16; date +%T'
echo "ALL PREVIEWS DONE"; date
