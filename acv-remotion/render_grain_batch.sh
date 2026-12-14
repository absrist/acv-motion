#!/bin/bash
# 2026-12-12: grain lowered to 15-18% (user). New versions only.
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p out/grain
mp4() { npx remotion render "$1" "out/grain/$2.mp4" --crf 15 --concurrency=2 >/dev/null 2>&1 && { [ -f "$G/$2.mp4" ] && echo "EXISTS $2" || { cp "out/grain/$2.mp4" "$G/" && echo "ok $2"; }; } || echo "FAIL $2"; }
mp4 CH06-S01-ChapterCard-v2 CH06_S01_chapter_card_v3
mp4 CH02-S06-TaxiBox CH02_S06_1999_taxi_box_v2
mp4 CH05-S02-LockdownBoxes CH05_S02_lockdown_boxes_v2
mp4 CH07-S04-FloodBoxes CH07_S04_floods_boxes_v2
mp4 CH07-S06-TankerBoxes CH07_S06_tankers_boxes_v2
mp4 CH05-S04a-OfficeWindowsDark CH05_S04a_office_windows_go_dark_v3
mp4 CH06-S07-FlyoverDuskPush CH06_S07_unfinished_flyover_dusk_v3
mp4 CH00-S04-MontageBoxes CH00_S04_montage_boxes_v2
echo done
