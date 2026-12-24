#!/bin/bash
# previews of the moves while the long render waits a moment
cd "$(dirname "$0")"; L=$(pgrep -f "MacOS/Blender -b -y" | head -1); [ -n "$L" ] && kill -STOP $L; trap '[ -n "$L" ] && kill -CONT $L' EXIT; T=/private/tmp/claude-501/s/712565198575/scratchpad/prev
for b in "$@"; do blender -b ch03_$b.blend --python preview_move.py -- $T/$b > logs/${b}_preview.log 2>&1; echo "$b $? $(ls $T/$b | wc -l)"; done
