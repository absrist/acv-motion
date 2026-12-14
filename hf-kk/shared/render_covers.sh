#!/bin/bash
# Render lofi cover videos + thumbnails: render_covers.sh slug1 slug2 ...
export PATH="/c/Program Files/nodejs:$PATH"
R=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion; OUT="/d/Kannada/Kannada Klub/18 Kannada Lofi Covers/Videos"; mkdir -p "$OUT"
cd $R
for n in "$@"; do
  name=$(python -c "import json,sys;print([x for x in json.load(open('src/acv/kk_covers.json',encoding='utf-8')) if x['slug']=='$n'][0]['file'])")
  npx remotion render KKCV-$n out/kkcv_$n.mp4 --crf 16 --log=error && cp out/kkcv_$n.mp4 "$OUT/$name.mp4" && echo "video $n -> $name"
done
