#!/bin/bash
# Review round 2: ring roads + main roads on every Bengaluru map. New versions only, nothing overwritten.
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p out/roads
mp4() { npx remotion render "$1" "out/roads/$2.mp4" --crf ${3:-14} --concurrency=2 >/dev/null 2>&1 && { [ -f "$G/$2.mp4" ] && echo "EXISTS $2" || { cp "out/roads/$2.mp4" "$G/" && echo "ok $2"; }; } || echo "FAIL $2"; }
mp4 CH04-S05-ORR-v2 CH04_S05_orr_stretch_v3 17
mp4 CH04-S08-Metro-v2 CH04_S08_metro_lines_v3 17
mp4 CH06-S03-ManyHands-v2 CH06_S03_many_hands_v3
mp4 CH00-BuiltUpMap CH00_builtup_8to87_v4
mp4 CH01-S09-City1973 CH01_S09_city_1973_v2
mp4 CH03-S05-LakesVanish CH03_S05_lakes_vanish_v2
mp4 CH03-S06-Edge CH03_S06_edge_swallows_v2
mp4 CH03-S09-Boundary CH03_S09_city_limit_v2
echo done
