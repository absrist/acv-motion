M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; R=$M/renders/INTRO_S04b_farm-people_v1; O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe
D="S:/ACViO/Veerappan - The Man The Forest Hid"; F="$D/05 Videos/Graphics/Cold open v1/INTRO_S04b_farm-people_v1.mp4"; P="$D/10 Exports/Review Drafts/INTRO_S04b_farm-people_v1_720p.mp4"
until grep -q "^DONE" $M/renders/logs/INTRO_S04b_farm-people_v1.log; do sleep 3; done
[ -e "$F" ] && { echo "exists already: $F"; exit 1; }
mkdir -p $O/last; for n in 0376 0377 0378 0379 0380 0381 0382 0383 0384; do cp ${R}_frames/f_$n.png $O/last/; done
$PY -I $M/figures/farm_people_post_v1.py $O/last ${R}_graded; ls ${R}_graded | wc -l
$FF -v error -y -framerate 24 -i ${R}_graded/f_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart "$F"
$FF -v error -y -i "$F" -vf "scale=1280:720:in_color_matrix=bt709:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 19 -preset medium -an -movflags +faststart "$P"
$PY - "$F" $O <<'PYE'
import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); P=None; d=[]; m=[]; k=[]; n=0
while True:
    ok,f=c.read()
    if not ok: break
    n+=1; g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(960,540),interpolation=cv2.INTER_AREA).astype(np.float32); m.append(g.mean())
    if P is not None: d.append(np.abs(g-P).mean())
    P=g
    if n in (1,200,384): k.append(f)
d=np.array(d); m=np.array(m); s=np.abs(np.diff(m)); print("frames",n,f"size {k[0].shape[1]}x{k[0].shape[0]} change median {np.median(d):.2f} max {d.max():.2f} at {d.argmax()+2}, light step max {s.max():.3f} at {s.argmax()+2}")
for i,f in enumerate(k): cv2.imwrite(sys.argv[2]+f"/farm_full_{i}.png",f)
PYE
ls -la "$F" "$P" | awk '{print $5}'
