# renders the date layers of build_ch04-12_dates_v1.py on the PC, [lanes] side by side; a finished file is never made again
cd "$(dirname "$0")/dates-04-12"; export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1
one(){ n=$1; f=$2; c=${n%%_*}; [ "$c" = ENDING ] && d="ENDING v1" || d="$c v1"; O="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/$d/Overlays"; mkdir -p "$O"; [ -f "$O/${n}_dates_v1.mov" ] && { echo "there $n"; return; }
  nice -n 10 node C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs render $n -o $n/$n.mov --fps 24 --browser-gpu --workers 1 --quality high --format mov < /dev/null > $n.log 2>&1
  k=$(C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe -i $n/$n.mov -map 0:v -c copy -f null - 2>&1 | grep -oE 'frame= *[0-9]+' | tail -1 | grep -oE '[0-9]+'); [ "$k" = "$f" ] || { echo "$(date +%T) BAD $n $k of $f"; return; }
  # HyperFrames writes 15 MB a second for a still date; -qscale 9 keeps 53 dB at a third of the size
  C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe -v error -y -i $n/$n.mov -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8 -qscale:v 9 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 $n/small.mov < /dev/null && cp $n/small.mov "$O/${n}_dates_v1.mov" && rm $n/$n.mov $n/small.mov; echo "$(date +%T) OK $n $k"; }
export -f one; xargs -P ${1:-1} -L 1 bash -c 'one $0 $1' < list.txt; echo DATES DONE
