#!/bin/bash
# 2026-12-12: chapter cards with a moving illustration under the title (user request). New versions only.
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p out/cards
mp4() { npx remotion render "$1" "out/cards/$2.mp4" --crf 14 --concurrency=2 >/dev/null 2>&1 && { [ -f "$G/$2.mp4" ] && echo "EXISTS $2" || { cp "out/cards/$2.mp4" "$G/" && echo "ok $2"; }; } || echo "FAIL $2"; }
for n in 1 2 3 4 5 6; do mp4 CH0$n-S01-ChapterCard-v2 CH0${n}_S01_chapter_card_v2; done
mp4 CH08-S00-ChapterCard CH08_S00_chapter_card_v1
echo done
