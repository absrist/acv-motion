#!/bin/bash
# mac_kit.sh <work folder>: a private copy of the shared kit for this Mac (2 Jan 2027); prints the folder to run the kit's scripts from. Nothing in stages/ is changed.
# Takes the PC's newest stages/*.py over ssh (or this Mac's copies if the PC is off) and adds the Mac's own shots (shots_mac.json). Render with RF_BLOCK="...;mac_views.py".
set -e; R="$(cd "$(dirname "$0")" && pwd)"; B="$(dirname "$R")"; T="$(cd "$B/../../.." && pwd)"; W="$1"; K="$W/motion/blender/bengaluru"; mkdir -p "$K/stages/lpcity/frames"
scp -q -o ConnectTimeout=8 "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/*.py" "acv-pc:C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/bengaluru/stages/*.json" "$K/stages/" || { echo "PC not reached: this Mac's copies"; cp "$B"/stages/*.py "$B"/stages/*.json "$K/stages/"; }
ln -sfn "$T/blender-assets" "$W/blender-assets"; ln -sfn "$T/motion/_kit" "$W/motion/_kit"; ln -sfn "$B/assets" "$K/assets"; ln -sfn "$B/stages/lpcity/data" "$K/stages/lpcity/data"; for f in "$B"/stages/lpcity/*.npz; do ln -sfn "$f" "$K/stages/lpcity/"; done
python3 - "$K/stages/lpshots.json" "$R/shots_mac.json" <<'PY'
import sys, json
a, b = [json.load(open(p, encoding="utf-8")) for p in sys.argv[1:]]; a.update(b); json.dump(a, open(sys.argv[1], "w"), indent=1)
PY
echo "$K/stages"
