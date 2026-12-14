#!/bin/bash
# Renders the cold-open graphics, the Sampangi story and the overlay kit, and copies them into the film folder.
export PATH="/c/Program Files/nodejs:$PATH"
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p "$G/Overlays" out/batch
mp4() { npx remotion render "$1" "out/batch/$2.mp4" --crf 14 $3 >/dev/null 2>&1 && cp "out/batch/$2.mp4" "$G/" && echo "ok $2" || echo "FAIL $2"; }
ov()  { npx remotion render "$1" "out/batch/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && cp "out/batch/$2.mov" "$G/Overlays/" && echo "ok $2" || echo "FAIL $2"; }
mp4 CH01-Sampangi-Kanteerava-Day CH01_sampangi_to_kanteerava_3d_v1 --gl=angle
mp4 CH00-S06-ReservoirGauge CH00_S06_krs_reservoir_gauge_v1
mp4 CH00-S07-Title CH00_S07_title_v1
ov CH00-S07-TitleAlpha CH00_S07_title_alpha_v1 '{"solid":false}'
ov OV-Fact CH00_S04_ov_congested_v1 '{"kicker":"2025","big":"2nd","sub":"most congested city in the world"}'
ov OV-Fact CH00_S04_ov_borewells_v1 '{"kicker":"MAR 2024","big":"6,900","count":6900,"sub":"of 13,900 borewells ran dry"}'
ov OV-Fact CH00_S05_ov_newhomes_v1 '{"kicker":"2025","big":"49,252","count":49252,"sub":"new homes launched"}'
ov OV-Stamp CH00_S02_ov_stamp_1973_v1 '{"text":"1973"}'
ov OV-Stamp CH00_S04_ov_stamp_sep2022_v1 '{"text":"SEP 2022"}'
ov OV-Stamp CH00_S04_ov_stamp_mar2024_v1 '{"text":"MAR 2024"}'
i=1
for n in "The Garden" "The Magnet" "The Build" "Stopped" "The Pause" "Who Runs the City" "The Thirst" "Epilogue"; do
  ov OV-Chapter "CH0${i}_S00_ov_chapter_v1" "{\"n\":\"$i\",\"name\":\"$n\",\"solid\":false}"
  i=$((i+1))
done
echo DONE
