# pre.sh SRCFOLDER OUTNAME FRAMES : every 3rd picture -> all pictures (ffmpeg guesses the ones between), then the farm's 2 tones and rain on each one -> S/v6/OUTNAME
S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad; FF=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe; V=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; T=$S/five/t_$2; [ -d $T ] && mv $T ${T}_old_$(date +%H%M%S); mkdir -p $T/a $T/b $S/v6/$2
i=1; for f in $S/five/$1/f*.png; do cp $f $T/a/$(printf t_%04d.png $i); i=$((i+1)); done
$FF -v error -y -framerate 8 -i $T/a/t_%04d.png -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop=30,trim=end_frame=$3,setpts=N/24/TB" -r 24 $T/b/f_%04d.png < /dev/null
nice -n 15 $PY -I $V/figures/farm_people_post_v1.py $T/b $S/v6/$2 --zoom 1 1 --first 1 --last $3 --workers 8; ls $S/v6/$2 | wc -l
