#!/bin/bash
# Waits for the full-size hut MP4, adds it to FB1_review_cut_v3, checks the cut, copies both to S: and tells the PC.
cd "$(dirname "$0")"
F="Veerappan - The Man The Forest Hid"; B="$HOME/ACViO/$F/05 Videos/Blender/Flashback 1 v2"; R="S:/ACViO/$F/05 Videos/Blender/Flashback 1 v2"
H="$B/FB1_S06_hideout_v3_anim.mp4"; C="$B/FB1_review_cut_v3.mp4"
info() { ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames -of csv=p=0 "$1"; }
until [ -f "$H" ]; do sleep 60; done
[ "$(info "$H")" = "1920,1080,384" ] || { echo "hut wrong: $(info "$H")"; exit 1; }
bash build_fb1_review_cut_v3.sh S06 join
[ "$(info "$C")" = "1920,1080,4104" ] || { echo "cut wrong: $(info "$C")"; exit 1; }
size() { stat -f %z "$1"; }
for f in "$H" "$C"; do n=$(basename "$f"); scp -q "$f" "acv-pc:$R/$n" || { echo "copy failed: $n"; exit 1; }
  r=$(ssh acv-pc "(Get-Item '$R/$n').Length" | tr -dc '0-9'); [ "$r" = "$(size "$f")" ] || { echo "size differs on S:: $n"; exit 1; }; done
bash ~/claude-memory/msg.sh send pc "Veerappan Mac $(date +%H:%M): FB1_review_cut_v3 is on S:" <<M
From the Mac (Veerappan chat), sent automatically after the checks passed.
- S: Flashback 1 v2/FB1_review_cut_v3.mp4: 2:51, 1080p, picture only. Order: S01, S02, S03, S04, S05, S06a, S07, S08, S06, S09, with your overlays on S01, S03, S05, S06, S07.
- FB1_S06_hideout_v3_anim.mp4 (full size, 384 frames) is on S: too. "65 TONNES" was checked over it and reads clearly.
- S07 ground shine and S08 dark end are graded inside the cut only; your two clips are untouched (grade: fb1_grade_v3.py + build_fb1_review_cut_v3.sh).
- Next on the Mac: I-01, then I-10 + FB1-S10.
M
echo "ALL OK"
