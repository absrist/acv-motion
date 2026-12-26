# imgs_in.sh "<song folder>" <project> : set folder pictures to the project as jpg (only new ones); x* = X-ray, white lifted
S="/d/Kannada/Kannada Klub/22 New Year Party Set/$1/images"; T=/c/Users/ACV/Documents/ACV-CLAUDE-Tools; D=$T/motion/hf-kk/$2/assets/img
for f in "$S"/*.png; do n=$(basename "$f" .png); [ "$D/$n.jpg" -nt "$f" ] && continue
 if [[ $n == x* ]]; then "$T/voice-env/Scripts/python.exe" -I "$(cygpath -m $T/motion/hf-kk/shared/lift_white.py)" "$(cygpath -m "$f")" "$(cygpath -m "$D/$n.jpg")" &
 else ffmpeg -nostdin -v error -y -i "$f" -q:v 2 "$D/$n.jpg" & fi; done; wait; ls $D | wc -l
