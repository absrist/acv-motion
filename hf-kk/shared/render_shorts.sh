#!/bin/bash
# Render vertical lofi cover Shorts (30-60 s): render_shorts.sh slug1 slug2 ... (no args = all 15). Skips ones already in Shorts.
export PATH="/c/Program Files/nodejs:$PATH"
R=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion; OUT="/d/Kannada/Kannada Klub/18 Kannada Lofi Covers/Shorts"; mkdir -p "$OUT"
cd $R
S="$@"; [ -z "$S" ] && S=$(python -c "import json;print(' '.join(x['slug'] for x in json.load(open('src/acv/kk_covers.json',encoding='utf-8'))))")
for n in $S; do
  name=$(python -c "import json;print([x for x in json.load(open('src/acv/kk_covers.json',encoding='utf-8')) if x['slug']=='$n'][0]['file'])")
  [ -f "$OUT/$name - Short.mp4" ] && { echo "skip $n"; continue; }
  npx remotion render KKCV-$n-Short out/kkcv_${n}_short.mp4 --crf 18 --log=error && cp out/kkcv_${n}_short.mp4 "$OUT/$name - Short.mp4" && echo "short $n -> $name - Short"
done
