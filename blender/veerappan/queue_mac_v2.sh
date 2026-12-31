#!/bin/bash
# The Mac's loop for the shared list render_queue_v1.py (which lives on the PC). Mac, 27 Dec 2026.
#   bash queue_mac.sh            next scene, render, check, encode with grain, copy to S:, done; until nothing is left. Can be stopped and started again at any time.
#   touch "<state>/STOP"         stops after the clip that is running
# CLOSED (no yes from the user yet) = it renders nothing and ends. PC off = it goes on with the 3 scenes it has, copies and reports later.
# AHEAD=60 bash queue_mac.sh = it claims all its scenes at once, so it can work for days while the PC is off (31 Dec). First fetch all scene files.
# first.txt in the state folder: one name a line = these come first (v2).
# hold.txt in the state folder: one name a line = leave this scene alone for now (its claim stays). A scene file that is only on S: is fetched.
# Another list: VEER_DIR="Queue approved 26 Dec" (the folder under 05 Videos/Blender, here and on S:) and VEER_LIST=<its json on the PC>.
# A test: VEER_QUEUE and VEER_LIST = a throwaway folder and list ON THE PC, VEER_TEST=1 = own folders here and on S:.
C=~/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; V="$F/05 Videos/Blender"; B="05 Videos/Blender/${VEER_DIR:-Queue VI to the Ending}"; Q="$B"; G="05 Videos/Graphics"
[ -n "$VEER_DIR" ] && [ -z "$VEER_QUEUE" ] && VEER_QUEUE="S:/ACViO/Veerappan - The Man The Forest Hid/$B"
[ -n "$VEER_TEST" ] && { SC="$F/$Q/scenes"; Q="$Q/test"; G="$Q/Graphics"; } || SC="$F/$Q/scenes"
ST="$F/$Q/state Mac"; MS="05 Videos/Masters 10-bit"; mkdir -p "$ST/sheets" "$ST/logs"; touch "$ST/hold.txt" "$ST/claims.txt" "$ST/ready.txt" "$ST/done.txt" "$ST/failed.txt"; cd "$F" || exit 1; MINGB=${MINGB:-25}
mkdir "$ST/lock" 2>/dev/null || { p=$(cat "$ST/lock/pid" 2>/dev/null); [ -n "$p" ] && kill -0 "$p" 2>/dev/null && { echo "already running ($p)"; exit 1; }; }; echo $$ > "$ST/lock/pid"; trap 'rm -f "$ST/lock/pid"; rmdir "$ST/lock" 2>/dev/null' EXIT
say(){ echo "$(date +%H:%M) $*"; }
q(){ ssh -o ConnectTimeout=10 -o BatchMode=yes "${VEER_HOST:-acv-pc}" "${VEER_QUEUE:+\$env:VEER_QUEUE='$VEER_QUEUE'; }${VEER_LIST:+\$env:VEER_LIST='$VEER_LIST'; }python -I C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/render_queue_v1.py $*" </dev/null 2>/dev/null | tr -d '\r'; }
nf(){ ls "$1" 2>/dev/null | grep -c '^f_[0-9]*\.png$'; }
hand(){      # finished clips: copy to S: (sizes compared), then tell the list
  [ -s "$ST/ready.txt" ] || return 0; ssh -o ConnectTimeout=10 -o BatchMode=yes "${VEER_HOST:-acv-pc}" hostname </dev/null >/dev/null 2>&1 || return 0
  while read -r n d s <&3; do r="$G/${d//_/ }/$n.mp4"; o=$(bash ~/Documents/ACV-CLAUDE-Tools/scripts/to_s.sh "$r" </dev/null | head -1)
    case "$o" in ok*|have*) if q "done Mac $n $s" | grep -q "^done"; then echo "$n $s $(date '+%d %b %H:%M')" >> "$ST/done.txt"; grep -v "^$n " "$ST/ready.txt" > "$ST/ready.new"; mv "$ST/ready.new" "$ST/ready.txt"; say "clip $n on S:, ${s} s a frame"; fi;; *) say "copy error $n: $o";; esac
  done 3< <(cat "$ST/ready.txt"); }
while true; do
  [ -f "$ST/STOP" ] && { hand; say "DONE, stopped by the file STOP"; break; }
  hand; k=$((${AHEAD:-3} + $(wc -l < "$ST/hold.txt") + $(wc -l < "$ST/ready.txt") + $(wc -l < "$ST/failed.txt"))); ls=$(q list); a=""; on=1
  # v2 (Mac, 31 Dec): never asks for more scenes than the Mac already has on the list (at least 3), so AHEAD=60 doesn't take the PC's free scenes
  if echo "$ls" | grep -q "scenes,"; then r=$(echo "$ls" | grep -c "Mac running"); [ "$r" -lt 3 ] && r=3; [ "$k" -gt "$r" ] && k=$r; a=$(q "next Mac $k"); fi
  if echo "$a" | grep -q "^CLOSED"; then say "CLOSED: no full renders before the user's yes"; break; fi
  if echo "$a" | grep -qE '^(CH[0-9]+|ENDING)_[^ ]+ [0-9]+ [^ ]+ [^ ]+$'; then echo "$a" > "$ST/claims.new"; { [ -s "$ST/first.txt" ] && while read -r w; do grep "^$w " "$ST/claims.new"; done < "$ST/first.txt"; if [ -s "$ST/first.txt" ]; then awk 'NR==FNR{f[$1]=1;next} !($1 in f)' "$ST/first.txt" "$ST/claims.new"; else cat "$ST/claims.new"; fi; } > "$ST/claims.txt"; elif echo "$a" | grep -q "^NOTHING LEFT"; then : > "$ST/claims.txt"; else on=0; fi
  j=$(while read -r n fr nz d; do grep -q "^$n " "$ST/done.txt" "$ST/ready.txt" "$ST/failed.txt" "$ST/hold.txt" || { echo "$n $fr $nz $d"; break; }; done < "$ST/claims.txt")
  if [ -z "$j" ]; then [ $on = 1 ] && [ ! -s "$ST/ready.txt" ] && { [ -n "$VEER_TEST" ] || bash "$C/move_frames_mac.sh" "$ST" "$F/$Q/frames Mac"; say "DONE, nothing left ($(wc -l < "$ST/done.txt" | tr -d ' ') clips, $(wc -l < "$ST/failed.txt" | tr -d ' ') failed)"; break; }; sleep 60; continue; fi
  read -r n fr nz d <<< "$j"; X="$F/$Q/frames Mac/$n"; L="$ST/logs/$n.log"; smp=96; [ "$nz" = own ] && smp=0
  gb=$(df -g "$HOME" | awk 'NR==2{print $4}'); [ "$gb" -lt "$MINGB" ] && { say "error: only $gb GB free on the Mac, stopped"; break; }
  if [ ! -f "$SC/$n.blend" ] && [ -z "$(find "$V" -maxdepth 2 -name "$n.blend" | head -1)" ]; then R0="S:/ACViO/Veerappan - The Man The Forest Hid/$B/scenes/$n.blend"      # a scene the PC added later: fetch it from S:
    w=$(ssh -o ConnectTimeout=10 -o BatchMode=yes acv-pc "(Get-Item '$R0').Length" </dev/null 2>/dev/null | tr -dc 0-9)
    if [ -n "$w" ]; then scp -q "acv-pc:$R0.blur" "$SC/$n.blend.blur" </dev/null 2>/dev/null; scp -q "acv-pc:$R0" "$SC/$n.blend.new" </dev/null && [ "$w" = "$(stat -f %z "$SC/$n.blend.new")" ] && mv -f "$SC/$n.blend.new" "$SC/$n.blend" && say "$n: scene file fetched"
    else ssh -o ConnectTimeout=10 -o BatchMode=yes acv-pc hostname </dev/null >/dev/null 2>&1 || { say "$n: the PC is off, waiting for its scene file"; sleep 300; continue; }; fi; fi
  if [ -f "$SC/$n.blend" ]; then b="$SC/$n.blend"; bl=file; [ -s "$b.blur" ] && bl=$(tr -dc 0-9. < "$b.blur"); else b=$(find "$V" -maxdepth 2 -name "$n.blend" | head -1); bl=.5; fi; [ -f "$b" ] || { say "error: no file for $n"; echo "$n nofile" >> "$ST/failed.txt"; continue; }
  if [ "$b" = "$SC/$n.blend" ] && [ "$(nf "$X")" = 0 ]; then w=$(ssh -o ConnectTimeout=10 -o BatchMode=yes acv-pc "(Get-Item 'S:/ACViO/Veerappan - The Man The Forest Hid/$B/scenes/$n.blend').Length" </dev/null 2>/dev/null | tr -dc 0-9)      # the PC changed its scene since the copy: fetch it again
    [ -n "$w" ] && [ "$w" != "$(stat -f %z "$b")" ] && scp -q "acv-pc:S:/ACViO/Veerappan - The Man The Forest Hid/$B/scenes/$n.blend" "$b.new" </dev/null && [ "$w" = "$(stat -f %z "$b.new")" ] && mv -f "$b.new" "$b" && say "$n: newer scene file fetched"; fi
  say "$n starts, $fr frames ($(nf "$X") there)"
  for try in 1 2 3 4 5; do [ "$(nf "$X")" = "$fr" ] && break; [ $try -gt 1 ] && sleep 30
    while pmset -g batt | grep -q "Battery Power" && [ "$(pmset -g batt | grep -oE '[0-9]+%' | tr -d %)" -lt 15 ]; do sleep 60; done      # wall power gone and nearly empty: wait
    VEER_NOISE=$nz VEER_BLUR=$bl RF_START=1 RF_END=$fr blender -b -y "$b" --python "$C/render_frames.py" -- "$X" $smp >> "$L" 2>&1 </dev/null; done
  [ "$(nf "$X")" = "$fr" ] || { say "error $n: $(nf "$X") of $fr frames"; echo "$n frames" >> "$ST/failed.txt"; continue; }
  s=$(grep -oE '^FRAME [0-9]+ [0-9.]+s' "$L" | awk '{v=$3; sub("s","",v); t+=v; c++} END{printf "%.1f", c ? t/c : 0}'); D="$F/$G/${d//_/ }"; mkdir -p "$D"; M="$D/$n.mp4"
  [ -f "$M" ] && [ ! -f "$ST/logs/$n.made" ] && { say "error $n: a clip with this name is there already, not touched"; echo "$n exists" >> "$ST/failed.txt"; continue; }
  if [ ! -f "$M" ]; then ffmpeg -v error -y -framerate 24 -i "$X/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$D/_$n.part.mp4" </dev/null && mv "$D/_$n.part.mp4" "$M" && touch "$ST/logs/$n.made"; fi
  c=$(uv run --offline -q --with numpy --with pillow python -I "$C/clip_jumps_v1.py" "$M" "$ST/sheets/$n.png" </dev/null); say "$c"; echo "$c" >> "$ST/jumps.txt"
  echo "$c" | grep -q "| $fr | .*| empty 0 " || { say "error $n: check failed"; echo "$n check" >> "$ST/failed.txt"; continue; }
  echo "$n $d $s" >> "$ST/ready.txt"
  # clean master without grain (10 bit, ProRes 4444, 0.45 MB a frame, 59 dB), then the pictures move to the PC beside the next render: move_frames_mac.sh
  R="$F/$MS/${d//_/ }/$n.mov"; mkdir -p "$(dirname "$R")"; [ -f "$R" ] || { ffmpeg -v error -y -framerate 24 -i "$X/f_%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p10le" -c:v prores_ks -profile:v 4444 -qscale:v 4 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$R.part.mov" </dev/null && mv "$R.part.mov" "$R"; }
  if [ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$R")" = "$fr" ]; then grep -q "^$n " "$ST/tomove.txt" 2>/dev/null || echo "$n $fr $d" >> "$ST/tomove.txt"; [ -n "$VEER_TEST" ] && [ -z "$VEER_FRAMES_PC" ] || bash "$C/move_frames_mac.sh" "$ST" "$F/$Q/frames Mac" & else say "error $n: the clean master is not complete, the pictures stay"; fi
done
