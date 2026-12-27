#!/bin/bash
# road2.sh preview|final : the ambulance road of the cold open, version 2 (the lorry along the road). preview = 640x360, 20 samples, every 3rd frame, 1 to 190; final = 1080p, 96 samples, 240 frames. Then the approved look: acv_twotone.py with the distance pass, no rain (as chain_coldopen_pc_post.sh did for v1)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe
export VEER_FASTMIST=1 VEER_NOISE=.05 VEER_STOP=$S/pv/STOP_PC
if [ "$1" = final ]; then O=$V/renders/INTRO_S07_road_v2; N=240; SM=96; else export VEER_RES=640x360 VEER_EACH=3; O=$S/am/p5/road; N=190; SM=20; fi; mkdir -p $O $O/mist_named $O/graded
bash $S/pv/guard.sh $O/render.log "$B" -b $V/ambulance/road/road_v2.blend -y --python $V/kidnap/render_seq_v2.py -- $O camA $SM 1 $N; n=$(ls $O/f_*.png | wc -l); echo "$(date +%T) $n of $N frames"; [ "$1" = preview ] || [ "$n" = "$N" ] || exit 1
for f in $O/mist/m_*.png; do b=${f##*/m_}; cp $f $O/mist_named/f_$b; done
# the grade in 4 parts side by side: same seed per frame as in 1 run (seed = number of the picture)
$PY -I - "$O" <<'PYEOF'
import sys, os, glob, subprocess
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; K = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\motion\_kit\acv_twotone.py"; F = sorted(glob.glob(O + "/f_*.png"))
def one(kf): k, f = kf; b = os.path.basename(f); o = f"{O}/graded/{b}"; return 0 if os.path.exists(o) and os.path.getsize(o) > 1000 else subprocess.run([sys.executable, "-I", K, f, o, "--mist", f"{O}/mist_named/{b}", "--rain", "0", "--seed", str(k)], capture_output=True).returncode
with ThreadPoolExecutor(4) as ex: r = list(ex.map(one, enumerate(F)))
print("graded", len(r), "failed", sum(1 for x in r if x))
PYEOF
if [ "$1" = preview ]; then mkdir -p $S/am/pv/ROAD2; cp $O/graded/f_*.png $S/am/pv/ROAD2/; echo "preview pictures in am/pv/ROAD2"; exit; fi
if [ "$1" = final ]; then Z=noise=c0s=4:c0f=t+u,; else Z=; fi
$FF -v error -y -framerate 24 -i $O/graded/f_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,${Z}setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart $O/INTRO_S07_v2_$1.mp4 && echo "$(date +%T) clip $O/INTRO_S07_v2_$1.mp4"
