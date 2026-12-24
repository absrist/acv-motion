#!/bin/bash
# Veerappan_ch02-ch08_ready_shots_cut_v1 (PC, 22 Dec 23:40): every ready shot of chapters II to VIII in the Shot List's order, newest plate + layers,
# straight cuts, a black card with the chapter's name, NOTHING YET where there is a hole. Picture only. Mac only.
cd "$(dirname "$0")"; . ./cut_lib.sh; W="$A/05 Videos/Blender/_ch02-ch08_ready_shots_cut_v1_segments"; mkdir -p "$W"; P="$C10/Plates"; FG="$C10/Full graphics"
uv run --quiet --with pillow python -I - "$W" ../../acv-remotion/public/veer/fonts <<'PY'
import sys, os
from PIL import Image, ImageDraw, ImageFont
W, F = sys.argv[1:]; ft = lambda n, s: ImageFont.truetype(os.path.join(F, n), s)
for i, top, title, sub in [("c2","II","The Hut",""),("c3","III","The Jail","NOTHING YET"),("c4","IV","The Petition",""),("c5","V","The New Moon",""),("c6","VI","The Moustache",""),("c7","VII","The Medallion",""),("hole","","He kneels at the airport","NOTHING YET, NEEDS ARCHIVE FOOTAGE"),("c8","VIII","The Verdict","")]:
    im = Image.new("RGB", (1920, 1080), (7, 10, 10)); d = ImageDraw.Draw(im)
    if top: d.text((960, 430), top, font=ft("CourierPrime-Bold.ttf", 44), fill=(255, 179, 71), anchor="mm")
    d.text((960, 530), title, font=ft("SpecialElite-Regular.ttf", 92 if top else 64), fill=(242, 240, 233), anchor="mm")
    if sub: d.text((960, 650), sub, font=ft("CourierPrime-Bold.ttf", 34), fill=(176, 178, 172), anchor="mm")
    im.save(f"{W}/{i}.png")
PY
c10() { seg $1 $2 "$P/CH10_$1_$3_plate_$4.mp4" "${@:5}"; }   # c10 <shot> <frames> <name> <plate version> <layers>
( for c in c2 c3 c4 c5 c6 c7 c8 hole; do still $c 60 "$W/$c.png"; done; for x in "S09a the-first-trips" "S09b the-deal-dies" "S09c nagappa-escapes" "S09d govindaraj-freed"; do set -- $x; seg $1 192 "$FG/CH10_$1_calendar-$2_v2.mp4"; done ) &
( c10 S06 480 camps-drift v2 "$V3"/CH10_S06_camps-drift_{routes,places,dates}_v3.mov; c10 S07 360 gopal-walks-in v2 "$V3"/CH10_S07_gopal-walks-in_{routes,places,dates}_v3.mov ) &
( c10 S08 240 survey v2 "$V3"/CH10_S08_survey_{routes,places,dates}_v3.mov; c10 S10 600 nagappa-gets-out v3 "$V3"/CH10_S10_nagappa-gets-out_{routes_v3,places_v4,dates_v3}.mov ) &
( c10 S11a 240 govindaraj-freed v2 "$V3"/CH10_S11a_govindaraj-freed_{routes,places,dates}_v3.mov; c10 S11b 240 erode-night v3 "$V3"/CH10_S11b_erode-night_{routes_v3,places_v4,dates_v3}.mov
  ffmpeg -v error -y -i "$W/S11a.mp4" -i "$W/S11b.mp4" -filter_complex "[0][1]xfade=transition=fade:duration=1:offset=9,setsar=1[o]" -map "[o]" $ENC "$W/S11.mp4"; echo "S11 $(count "$W/S11.mp4") of 456" ) &
( c10 S13 720 release-night v3 "$V3"/CH10_S13_release-night_{routes_v4,places_v4,dates_v3}.mov ) &
( c10 S14 480 home-by-helicopter v2 "$V3"/CH10_S14_home-by-helicopter_{routes,places,dates}_v3.mov; M="$FG/CH10_S15_helicopters-map"; seg S15 360 "${M}_plate_v3.mp4" "${M}_routes_v3.mov" "${M}_places_v5.mov" "${M}_dates_v3.mov"; c10 S12 480 camps-drift-south v2 "$V3"/CH10_S12_camps-drift-south_{routes,places}_v3.mov ) & wait
t=0; : > "$W/list.txt"; : > "$W/starts.txt"
for s in c2 S06 S07 S08 S09a c3 c4 S09b c5 S09c S10 c6 S09d S11 c7 S13 S14 S15 hole c8 S12; do [ -f "$W/$s.mp4" ] || { echo "STOP: missing $s"; exit 1; }; echo "file '$W/$s.mp4'" >> "$W/list.txt"; echo "$t $s" >> "$W/starts.txt"; t=$((t+$(count "$W/$s.mp4"))); done
cat "$W/starts.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" Veerappan_ch02-ch08_ready_shots_cut_v1 $t
