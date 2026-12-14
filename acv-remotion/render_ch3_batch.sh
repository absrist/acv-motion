#!/bin/bash
# Renders the Chapter 3 graphics and overlays into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH03-S01-ChapterCard CH03_S01_chapter_card_v1
mp4 CH03-S03-BuiltSteps CH03_S03_built_steps_v1
mp4 CH03-S05-LakesVanish CH03_S05_lakes_vanish_v1
mp4 CH03-S06-Edge CH03_S06_edge_swallows_v1
mp4 CH03-S09-Boundary CH03_S09_city_limit_v1
mp4 CH03-S10-TowerLines CH03_S10_tower_lines_v1
ov OV-Stamp CH03_S02_ov_stamp_1984_2022_v1 '{"text":"1984","sub":"TO 2022"}'
ov OV-Place CH03_S04_ov_bus_station_v1 '{"name":"KEMPEGOWDA BUS STATION","sub":"OPENED 1969 · ON THE BED OF DHARMAMBUDHI TANK"}'
ov OV-Fact CH03_S08_ov_homes_2025_v1 '{"kicker":"NEW HOMES LAUNCHED, 2025","big":"49,252","count":49252,"sub":"the most in any year"}'
echo DONE
