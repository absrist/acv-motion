#!/bin/bash
# night_off7.sh (user, 1 Jan 2027, about 21:00: "Finish all and shut down. Ask MAc to do the same"; counts for this night only): switches the PC off when EVERYTHING is finished.
# 23:22: never before the Mac's last 2 clips are on S: (the PC is the faster one now).
# It waits for the file ALL_CHECKED (Claude makes it after the last checks). If the chat can't go on by itself: 75 minutes after the last picture (Ending S13) is done and nothing renders any more.
# It does not shut down when FL Studio, Premiere, Audacity, After Effects, Photoshop or a video player is open (then the user is working), or when the file KEEP_ON lies in this folder.
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; L=$S/pv/night_off.log; say(){ echo "$(date '+%d %b %T') $*" | tee -a $L; }
LAST=${LAST:-"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/claims/ENDING_S13_temple-flame_v2/done.txt"}; WAIT=${WAIT:-4500}; STEP=${STEP:-20}; OK=${OK:-$S/pv/ALL_CHECKED}; t=0
APPS='^FL64\|^FL\.exe\|^Adobe Premiere\|^Audacity\|^AfterFX\|^Photoshop\|^vlc\|^Microsoft\.Media\.Pl\|^Video\.UI\|^wmplayer'; C=${CL:-"S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/claims"}; mac_in(){ [ -e "$C/CH11_S16_mobile-phone_v2/done.txt" ] && [ -e "$C/CH11_S10_room-in-the-mirror_v2/done.txt" ]; }; work(){ tasklist | grep -qi "^blender.exe\|^ffmpeg.exe"; }
say "off7: waits until everything is finished"
while [ ! -e "$OK" ]; do sleep $STEP; if [ -e "$LAST" ] && mac_in && ! work; then t=$((t + STEP)); else t=0; fi; [ $t -ge $WAIT ] && { say "off7: the last picture is done, nobody checked for $WAIT s"; break; }; done
for i in $(seq 1 64); do work || break; sleep 15; done; work && { say "off7: NOT shut down, a render or encode still runs"; exit 0; }
a=$(tasklist | grep -i -o "$APPS" | head -1); [ -n "$a" ] && { say "off7: NOT shut down: $a is open, the user is working"; exit 0; }
[ -e $S/pv/KEEP_ON ] && { say "off7: KEEP_ON is there: nothing done"; exit 0; }
say "off7: shutting down"; [ -n "$DRY" ] && { say "off7: (only a test)"; exit 0; }
shutdown.exe //s //t 120 //c "Claude: everything is finished, the PC turns itself off (your wish of 1 Jan, 21:00: Finish all and shut down). Everything is saved. To keep it on: run  shutdown /a"
