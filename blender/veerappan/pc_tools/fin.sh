# fin.sh NAME FRAMES "FOLDER in Graphics": raw check, encode with fine grain, clip check, 720p preview, copy to S: (never overwrites)
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; R=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders; F=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
n=$1; N=$2; G="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/$3"; O=$S/st/out; mkdir -p "$O" "$G"
[ "$(ls $R/${n}_frames | grep -c png)" = "$N" ] || { echo "$n: not complete"; exit 1; }
GR="noise=c0s=6:c0f=t+u,"; [ -f "$R/final/$n.post" ] && GR=""      # night shots of the farm already have their grain from the rain step (post.sh)
echo "== $n raw"; "$PY" $S/clips/raw.py $R/${n}_frames $N
[ -e "$O/$n.mp4" ] || nice -n 10 "$F" -v error -threads 8 -framerate 24 -i $R/${n}_frames/f_%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,${GR}setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 14 -tune grain -preset slow -movflags +faststart $O/$n.mp4
echo "== clip"; "$PY" $S/clips/chk.py $O/$n.mp4 $n
[ -e "$O/${n}_720p.mp4" ] || nice -n 10 "$F" -v error -threads 4 -i $O/$n.mp4 -vf "scale=1280:720:in_color_matrix=bt709:out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -crf 18 -preset medium -an -movflags +faststart $O/${n}_720p.mp4
cp -n "$O/$n.mp4" "$G/$n.mp4"; cmp "$O/$n.mp4" "$G/$n.mp4" && echo "on S: $3/$n.mp4 $(stat -c %s "$G/$n.mp4" | awk '{print int($1/1e6)" MB"}')"
