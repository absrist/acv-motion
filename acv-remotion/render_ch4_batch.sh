#!/bin/bash
# Renders the Chapter 4 graphics and overlays into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH04-S01-ChapterCard CH04_S01_chapter_card_v1
mp4 CH04-S03-Vehicles CH04_S03_vehicles_vs_roads_v1
mp4 CH04-S04-OneKm CH04_S04_one_km_900_v1
mp4 CH04-S05-ORR CH04_S05_orr_stretch_v1
mp4 CH04-S06-TwoClocks CH04_S06_two_clocks_v1
mp4 CH04-S08-Metro CH04_S08_metro_lines_v1
mp4 CH04-S09-Loop CH04_S09_road_loop_v1
ov OV-Place CH04_S02_ov_outer_ring_road_v1 '{"name":"OUTER RING ROAD","sub":"PEAK HOUR"}'
ov OV-Fact CH04_S06_ov_second_most_congested_v1 '{"kicker":"WORLD TRAFFIC RANKING, 2025","big":"2nd","sub":"most congested city, after Mexico City"}'
ov OV-Fact CH04_S06_ov_hours_lost_v1 '{"kicker":"LOST IN RUSH HOUR, EACH YEAR","big":"168 hours","sub":"about seven days per driver"}'
ov OV-Stamp CH04_S07_ov_stamp_oct2011_v1 '{"text":"OCTOBER 2011"}'
echo DONE
