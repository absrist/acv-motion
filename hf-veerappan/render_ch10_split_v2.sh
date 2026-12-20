#!/bin/bash
# CH10 split for Premiere (2026-12-20 16:17, PC; user: "lets keep the overlays separate. We can comp that in premiere pro.
# Just get the blender comps... Make sure you name them properly"). Per shot:
#   Plates/CH10_<S>_<what>_plate_v2.mp4      the graded Blender plate + the look's grade, vignette and grain (H.264)
#   Overlays/CH10_<S>_<what>_overlay_v2.mov  date, counter, routes, labels, cards on transparent (ProRes 4444 + alpha)
# In Premiere: plate on V1, its overlay on V2 at the same start. S11a + S11b: a 1 s dissolve at 9 s (on both tracks).
H=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan
PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
CLI=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
L=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/kidnap/renders/logs
OUT="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH10 final v2"
mkdir -p "$OUT/Plates" "$OUT/Overlays"; export PYTHONIOENCODING=utf-8 HYPERFRAMES_TELEMETRY_DISABLED=1
declare -A WHAT=( [S01]=descent-to-gajanur [S03]=first-night-walk [S04]=stf-at-dimbam [S06]=camps-drift
  [S07]=gopal-walks-in [S10]=nagappa-gets-out [S11a]=govindaraj-freed [S11b]=erode-night [S12]=camps-drift-south
  [S13]=release-night [S14]=home-by-helicopter )
one() {  # shot, pass (plate|overlay)
  local s=$1 p=$2 ext=mp4 fmt="--crf 14" n="CH10_$1_${WHAT[$1]}_$2_v2"
  [ $p = overlay ] && { ext=mov; fmt="--format mov"; }
  local dst="$OUT/$( [ $p = plate ] && echo Plates || echo Overlays )/$n.$ext"
  [ -f "$dst" ] && { echo "have $n"; return; }
  local t=$(date +%s)
  CH10_PASS=$p $PY -I $H/build_ch10_final_v2.py $s > "$L/split_${s}_$p.log" 2>&1
  (cd $H/ch10-final/$s-$p && rm -f renders/*.$ext && node $CLI render -o renders/$n.$ext $fmt --fps 24 --browser-gpu --workers 1 >> "$L/split_${s}_$p.log" 2>&1)
  cp $H/ch10-final/$s-$p/renders/$n.$ext "$dst" && echo "$n $(( $(date +%s) - t )) s $(date +%H:%M)" || echo "$n FAILED (see split_${s}_$p.log)"
}
for s in S14 S01 S03 S04 S06 S07 S10 S11a S11b S12 S13; do one $s plate; one $s overlay; done
echo SPLIT_DONE > "$L/split_v2_done.txt"
