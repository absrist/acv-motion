#!/bin/bash
# render.sh <project> [workers]  : renders hf-kk/<project>/renders/<project>.mp4 on the processor only, and FAILS if any picture is missing.
# The renderer does not follow links that point outside the project (2 Jan 2027: a Short came out without pictures), so a linked assets/img becomes a real copy first.
cd "$(dirname "$0")/../$1" || exit 1; export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1
if [ -L assets/img ]; then T=$(readlink -f assets/img); rm assets/img && cp -r "$T" assets/img || exit 1; echo "assets/img was a link: now a copy"; fi
mkdir -p renders; date +%T
nice -n 10 node C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs render -o renders/$1.mp4 --fps 30 --crf 17 --workers ${2:-4} --no-browser-gpu > renders/$1.log 2>&1 || { echo "RENDER FAILED"; tail -c 400 renders/$1.log; exit 1; }
N=$(grep -ac "404 Not Found\|media_load_failed" renders/$1.log); [ "$N" = 0 ] || { echo "BAD: $N missing files, see renders/$1.log"; exit 2; }
ls -l renders/$1.mp4; date +%T
