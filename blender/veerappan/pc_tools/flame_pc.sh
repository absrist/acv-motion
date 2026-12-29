#!/bin/bash
# flame_pc.sh: the temple flame (Ending S13), the 1 scene of the shared list that is marked "byhand": 2 layers of light (day still + flame), put together afterwards, then the same end as every other scene (check, clip, copy on S:, done, master).
# queue_pc_v2.sh calls it as its last job. It can be started again at any time: finished pictures stay. It gives way to FL Studio & co. like the loop (guard.sh). Stop switch: STOP_PC
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=${R:-$V/renders}; B=${B:-"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"}
grep -q "^ENDING_S13_temple-flame_v2 " "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/HOLD.txt" 2>/dev/null && { echo "the last picture waits for the user's yes: render_queue_v1.py yes ENDING_S13_temple-flame_v2, then start this again"; exit 1; }      # 29 Dec
QD=${VEER_QUEUE:-"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending"}; n=ENDING_S13_temple-flame_v2; SC=${SC:-$V/renders/final/$n.blend}; LAY=$R/ENDING_S13_flame-layers_v2; RANGES=${RANGES:-"268-291 745-844"}; N=${N:-544}; FIN=${FIN:-$S/st/fin.sh}; MAS=${MAS:-$S/st/master.sh}; log=$R/logs/$n.log
C="$QD/claims/$n"; [ -e "$C/done.txt" ] && { echo "flame: done before"; exit 0; }; [ -e "$C/skip.txt" ] && { echo "flame: skipped"; exit 0; }; [ -f "$SC" ] || { echo "flame: $SC is missing"; exit 1; }
# 29 Dec: a brass lamp instead of a flame in the air; it stands on its stone and burns, the evening comes slowly round it (flame_standing_v1.py; its times fit the user's rough reading of 28 Dec: with the final voice only the mix is made again). 268 to 291 = it's lit, 745 to 844 = it burns.
# The version in which somebody unseen moves the lamp in circles: RANGES="268-861" and flame_comp_v2.py (flame_pc_v2-circles.sh)
export VEER_GPU=1 VEER_STOP=${VEER_STOP:-$S/pv/STOP_PC}; unset VEER_NOISE; mkdir -p "$C" $LAY $R/${n}_frames $R/logs; [ -e "$C/who.txt" ] || echo "PC $(date '+%d %b %H:%M')" > "$C/who.txt"
ALL=0; for r in $RANGES; do ALL=$((ALL + ${r#*-} - ${r%-*} + 1)); done
cntl(){ local c=0 r i; for r in $RANGES; do for i in $(seq ${r%-*} ${r#*-}); do [ -s $LAY/$(printf 'flame_%04d.exr' $i) ] && c=$((c + 1)); done; done; echo $c; }; n0=$(cntl); t0=$(date +%s); echo "$(date +%T) start $n ($n0 of $ALL flame pictures there)"
bash $S/pv/guard.sh $log "$B" -b "$SC" -y --python $V/chapter6/flame_layers_v2.py -- $LAY day || { echo "flame: stopped"; exit 1; }
for r in $RANGES; do bash $S/pv/guard.sh $log "$B" -b "$SC" -y --python $V/chapter6/flame_layers_v2.py -- $LAY flame ${r%-*} ${r#*-} || { echo "flame: stopped"; exit 1; }; done
n1=$(cntl); s=$(( n1 > n0 ? ($(date +%s) - t0) / (n1 - n0) : 0 )); echo "$(date +%T) $n: $n1 of $ALL flame pictures, $s s each"
[ -e $LAY/day_0001.exr ] && [ "$n1" = $ALL ] || { echo "flame: not complete, start it again"; exit 1; }
"$B" -b --factory-startup -y --python $V/chapter6/flame_standing_v1.py -- $LAY $R/${n}_frames < /dev/null >> $log 2>&1
[ "$(ls $R/${n}_frames | grep -c png)" = "$N" ] || { echo "flame: the mix has $(ls $R/${n}_frames | grep -c png) of $N pictures"; exit 1; }
bash $FIN $n $N "ENDING v1" > $R/logs/fin_$n.txt 2>&1; grep -h "on S:\|not complete\|Error\|JUMP\|jump" $R/logs/fin_$n.txt | tail -3
grep -q "on S:" $R/logs/fin_$n.txt && python -I $V/render_queue_v1.py done PC $n $s && bash $MAS $n "ENDING v1"
