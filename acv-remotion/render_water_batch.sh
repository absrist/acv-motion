#!/bin/bash
# 2026-12-12: Kaveri route v3, drought-taluk map, under the city, borewells, monsoon (helper-built, checked). New versions only.
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p out/rev
mp4() { npx remotion render "$1" "out/rev/$2.mp4" --crf 14 --concurrency=2 >/dev/null 2>&1 && { [ -f "$G/$2.mp4" ] && echo "EXISTS $2" || { cp "out/rev/$2.mp4" "$G/" && echo "ok $2"; }; } || echo "FAIL $2"; }
mp4 CH07-S02-Kaveri3 CH07_S02_kaveri_route_v3
mp4 CH07-S05a-DroughtMap CH07_S05a_drought_taluks_v1
mp4 CH07-S03-UnderCity-v2 CH07_S03_under_the_city_v2
mp4 CH07-S06-Borewells-v2 CH07_S06_borewells_dry_v2
mp4 CH08-S01-Monsoon-v2 CH08_S01_monsoon_2026_v2
echo done
