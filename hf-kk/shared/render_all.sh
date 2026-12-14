#!/bin/bash
export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1
H=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-kk; K="/d/Kannada/Kannada Klub"; P=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
go(){ proj="$1"; out="$2"; dest="$3"; cd "$H/$proj" && node $P render -o renders/final.mp4 --fps 30 --crf 17 --workers 4 2>&1 | grep -E "rendered in|rror" ; mkdir -p "$K/$dest/video"; cp "$H/$proj/renders/final.mp4" "$K/$dest/video/$out.mp4" && echo "done $out"; }
go appana-hegalu "Appana Hegalu - Lyric Video" "19 Appana Hegalu"
go ilkal-seeri-hudugi "Ilkal Seeri Hudugi - Lyric Video" "20 Ilkal Seeri Hudugi"
go kannalle-ondu-kavithe "Kannalle Ondu Kavithe - Lyric Video" "21 Kannalle Ondu Kavithe"
go ilkal-seeri-hudugi-short "Ilkal Seeri Hudugi - Short" "20 Ilkal Seeri Hudugi"
go kannalle-ondu-kavithe-short "Kannalle Ondu Kavithe - Short" "21 Kannalle Ondu Kavithe"
mkdir -p "$K/19 Appana Hegalu/video"; cp $H/appana-hegalu-short/renders/appana_short.mp4 "$K/19 Appana Hegalu/video/Appana Hegalu - Short.mp4"
echo ALLDONE
