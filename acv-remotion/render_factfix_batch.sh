#!/bin/bash
# Fact-check corrections, 2026-12-11: new versions only, nothing overwritten.
export PATH="/c/Program Files/nodejs:/c/Users/ACV/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin:$PATH"
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/acv-remotion
G="/d/ACViO/Bengaluru - The City Running Out Of Room/05 Videos/Graphics"
mkdir -p out/fix
mp4() { npx remotion render "$1" "out/fix/$2.mp4" --crf 14 --concurrency=3 >/dev/null 2>&1 && { [ -f "$G/$2.mp4" ] && echo "EXISTS $2" || { cp "out/fix/$2.mp4" "$G/" && echo "ok $2"; }; } || echo "FAIL $2"; }
ov()  { npx remotion still "$1" "out/fix/$2.png" --frame=60 --props="$3" >/dev/null 2>&1
        npx remotion render "$1" "out/fix/$2.mov" --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --props="$3" >/dev/null 2>&1 && { [ -f "$G/Overlays/$2.mov" ] && echo "EXISTS $2" || { cp "out/fix/$2.mov" "$G/Overlays/" && echo "ok $2"; }; } || echo "FAIL $2"; }
mp4 CH04-S03-Vehicles CH04_S03_vehicles_vs_roads_v2
mp4 CH06-S05-Guarantees CH06_S05_five_guarantees_v2
ov OV-Place CH01_S05_ov_glass_house_v2 '{"name":"Lalbagh Glass House","sub":"Begun in 1889"}'
ov OV-Fact CH05_S07_ov_seven_districts_v2 '{"kicker":"KARNATAKA, 2021","big":"7 districts","sub":"recorded more deaths than births"}'
ov OV-Fact CH07_S04_ov_rain_one_day_v2 '{"kicker":"BENGALURU, 5 SEPTEMBER 2022","big":"131.6 mm","sub":"of rain in 24 hours, with nowhere to go"}'
ov OV-Fact CH07_S06_ov_tanker_price_v2 '{"kicker":"TANKER PRICE CAP, MARCH 2024","big":"Rs 1,000","sub":"for 12,000 litres, within 5 km"}'
npx remotion still CH04-S03-Vehicles out/fix/veh_f100.png --frame=100 >/dev/null 2>&1
npx remotion still CH06-S05-Guarantees out/fix/guar_f700.png --frame=700 >/dev/null 2>&1
echo done
