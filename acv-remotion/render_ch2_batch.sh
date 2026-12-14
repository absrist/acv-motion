#!/bin/bash
# Renders the Chapter 2 graphics and overlays into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH02-S01-ChapterCard CH02_S01_chapter_card_v1
mp4 CH02-S02-Institutions CH02_S02_institutions_map_v1
mp4 CH02-S04-Timeline CH02_S04_timeline_v1
mp4 CH02-S05-Population CH02_S05_population_v1
mp4 CH02-S07-Census CH02_S07_census_sheet_v1
ov OV-Stamp CH02_S03_ov_stamp_1985_v1 '{"text":"1985"}'
ov OV-Stamp CH02_S06_ov_stamp_1999_v1 '{"text":"1999"}'
echo DONE
