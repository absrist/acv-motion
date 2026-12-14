#!/bin/bash
# Renders the Chapter 1 graphics and overlays into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH01-S01-ChapterCard CH01_S01_chapter_card_v1
mp4 CH01-S09-City1973 CH01_S09_city_1973_v1
mp4 CH01-S02-NoRiver CH01_S02_no_river_map_v1
mp4 CH01-S04-TankChain CH01_S04_tank_chain_v1
ov OV-Stamp CH01_S03_ov_stamp_1537_v1 '{"text":"1537","sub":"Reconstruction"}'
ov OV-Place CH01_S05_ov_cubbon_park_v1 '{"name":"Cubbon Park","sub":"Laid out in 1870"}'
ov OV-Place CH01_S05_ov_glass_house_v1 '{"name":"Lalbagh Glass House","sub":"1889"}'
ov OV-Place CH01_S06_ov_iisc_v1 '{"name":"Indian Institute of Science","sub":"Opened 1909"}'
echo DONE
