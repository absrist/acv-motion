#!/bin/bash
# joinpv.sh FOLDER PICTURES OUT.mp4 SHEET.jpg "sec sec ..."   every-2nd-picture preview -> 24 fps clip in Review sheets, and a sheet of moments
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe; R="S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/Review sheets"; cd $S/night/$1 || exit 1; [ -e "$R/$3" ] && { echo "there already: $3"; exit 1; }
rm -rf seq; mkdir seq; i=1; for f in mv/f_*.png; do cp "$f" "seq/s_$(printf %04d $i).png"; i=$((i + 1)); done
nice -n 10 $FF -y -loglevel error -framerate 12 -i seq/s_%04d.png -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=30,trim=end_frame=$2,setpts=N/24/TB,scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" -r 24 -c:v libx264 -crf 17 -preset slow -movflags +faststart "$R/$3" < /dev/null
/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe -I - "$R/$3" "$4" $5 <<'P'
import cv2, sys, numpy as np
v = cv2.VideoCapture(sys.argv[1]); print(int(v.get(7)), "pictures", v.get(3), v.get(4), v.get(5)); L = []
for t in map(float, sys.argv[3:]): v.set(1, min(int(v.get(7)) - 1, int(t * 24))); f = cv2.resize(v.read()[1], (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(f, "%.1f" % t, (8, 24), 0, .7, (255, 255, 255), 2); L.append(f)
while len(L) % 3: L.append(L[0] * 0)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[i:i + 3]) for i in range(0, len(L), 3)]))
P
