# renders the pieces of build_ch04-12_typed_v1.py on the PC:  render_typed_pc.sh [lanes]   -> typed-04-12/out/ (a finished file is never made again)
#                                                             render_typed_pc.sh publish    -> copies what isn't there yet to 05 Videos/Graphics/<chapter>/Overlays | Full graphics | Pages
cd "$(dirname "$0")/typed-04-12"; mkdir -p out log; export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1 FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe
if [ "$1" = publish ]; then while read n f k; do c=${n%%_*}; case $k in ov) d=Overlays; e=mov;; black) d="Full graphics"; e=mp4;; page) d=Pages; e=mp4;; esac; O="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/$c v1/$d"; [ -f out/$n.$e ] || { echo "not rendered: $n"; continue; }; mkdir -p "$O"; [ -f "$O/${n}_v1.$e" ] && echo "there: $n" || { cp out/$n.$e "$O/${n}_v1.$e" && echo "copied: $n"; }; done < list.txt; exit; fi
one(){ n=$1; f=$2; k=$3; [ $k = ov ] && e=mov || e=mp4; [ -f out/$n.$e ] && return
  nice -n 10 node C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs render $n -o out/_$n.$e --fps 24 --browser-gpu --workers 1 --quality high --format $e < /dev/null > log/$n.log 2>&1
  g=$($FF -i out/_$n.$e -map 0:v -c copy -f null - 2>&1 | grep -oE 'frame= *[0-9]+' | tail -1 | grep -oE '[0-9]+'); [ "$g" = "$f" ] || { echo "$(date +%T) BAD $n $g of $f"; return; }
  # HyperFrames writes 15 MB a second for a still see-through layer; -qscale 9 keeps 53 dB at a third of the size
  if [ $e = mov ]; then $FF -v error -y -i out/_$n.mov -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8 -qscale:v 9 -vendor apl0 -color_primaries bt709 -color_trc bt709 -colorspace bt709 out/__$n.mov < /dev/null && mv out/__$n.mov out/$n.mov && rm out/_$n.mov; else mv out/_$n.mp4 out/$n.mp4; fi; echo "$(date +%T) OK $n $g"; }
export -f one; xargs -P ${1:-1} -L 1 bash -c 'one $0 $1 $2' < list.txt; echo TYPED DONE
