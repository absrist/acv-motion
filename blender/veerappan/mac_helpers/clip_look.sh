#!/bin/bash
# clip_look.sh CLIP.mp4 OUT_PREFIX : 9 pictures over the clip, the last one full size, blink, and the largest change against its neighbours (Mac, 30 Dec 2026)
m="$1"; o="$2"; C=~/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$m" | tr -dc 0-9); s=$(( (n+7)/8 ))
ffmpeg -v error -y -i "$m" -vf "select='not(mod(n,$s))+eq(n,$((n-1)))',scale=640:-1,tile=3x3" -frames:v 1 "${o}_9.png" &
ffmpeg -v error -y -i "$m" -vf "select='eq(n,$((n-1)))'" -frames:v 1 "${o}_end.png" &
uv run --offline -q --with numpy --with opencv-python-headless python -I $C/pc_tools/blink_check.py "${o}_b.jpg" 25 "$m" &
uv run --offline -q --with numpy --with opencv-python-headless python -I - "$m" <<'P' &
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]); p=None; D=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f,(960,540)),cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.int16)
    if p is not None: D.append(float(np.abs(g-p).mean()))
    p=g
D=np.array(D); s=np.array([np.median(D[max(0,i-3):i+4]) for i in range(len(D))]); r=D/np.maximum(s,.2); k=np.argsort(-r)[:4]; print("largest against neighbours (picture, change, neighbours):",[(int(i)+2,round(float(D[i]),2),round(float(s[i]),2)) for i in k])
P
wait
