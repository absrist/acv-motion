#!/bin/bash
# Tonight's last queue (25 Dec, 01:50; the user, through the PC: finish, then shut down). Replaces queue_ch03_draft.sh, draft3, after_draft3 and after_pages5. Chapter III's timing draft is built ONCE, with everything: last layers, 4K stills, long holds, seasons, rain, years. Then Chapter V's calendar and 2 pages, if it isn't later than 08:00. The 4 counters and the samples test wait (render_switch_v2_mac.sh, samples_test.sh). A finished file is never made again.
cd "$(dirname "$0")"; F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; V="$F/05 Videos/Blender/Chapter III v1"; O="$F/05 Videos/Graphics/CH03 v1/Overlays"; OUT="$F/10 Exports/Review Drafts/CH03_timing_draft_v1.mp4"; LOG="$PWD/logs/long.log"; HF=../../../hf-veerappan
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }; PY() { caffeinate -i uv run --offline -q --with numpy --with pillow --with opencv-python-headless python -I "$@"; }
while ps -axo command | grep -q "^[^ ]*Blender -b\|^bash queue_ch03_v4"; do sleep 5; done; say "RENDERS DONE"
while ps -axo command | grep -q "^bash queue_ch03_v5b" && [ "$(date +%H%M)" \< 0600 ]; do sleep 5; done
say "START last layers"; bash $HF/render_ch03_dates_mac.sh 2>&1 | tee -a "$LOG"; [ -f "$O/CH03_S04_dust_v1.mov" ] || PY dust_layer_s04.py "$O/CH03_S04_dust_v1.mov" 2>&1 | tee -a "$LOG"
still() { [ -f "stills/4k_$1_$(printf %04d $3).png" ] || caffeinate -i blender -b -y "$2.blend" --python ../flashback/render_frames_mac.py -- "$PWD/stills/4k_$1_" $3 $3 160 200 >> logs/blender_long.log 2>&1; ls "stills/4k_$1_$(printf %04d $3).png"; }
say "START 4K stills"; caffeinate -i blender -b -y ch03_s06_mmhills_v3.blend --python still_two_lights.py -- "$PWD/stills/4k_s06_" 240 240,312 160 200 1.04 >> logs/blender_long.log 2>&1; ls stills/4k_s06_c0240_*.png | tee -a "$LOG"; still s09 ch03_s09_door_v3 384 | tee -a "$LOG"
hold() { [ -f "$V/$1.mp4" ] || PY hold_push.py "$V/$2" $3 "stills/$4" $5 $6 .5,.5 .004 "$V/$1.mp4" 2>&1 | tee -a "$LOG"; }
read -r _ T97 T98 T99 LEN <<< "$(PY build_ch03_timing_draft_v2.py times)"; SEC=$(python3 -c "import math; print(math.ceil($LEN + 1))"); say "years at $T97 $T98 $T99, $SEC s"
{ [ -f "$V/CH03_S06_mmhills_long_v1.mp4" ] || PY hold_dusk_s06.py "$V/CH03_S06_mmhills_v1_frames" stills/4k_s06_c0240_l0240.png stills/4k_s06_c0240_l0312.png 30 "$V/CH03_S06_mmhills_long_v1.mp4" 2>&1 | tee -a "$LOG"; } &
hold CH03_S09_door_long_v1 CH03_S09_door_v2_frames 384 4k_s09_0384.png 360,384 26 &
{ [ -f "$V/CH03_S08_jail-wall_seasons_v4.mp4" ] || PY seasons_s08_v4.py wall "$V/CH03_S08_jail-wall_seasons_v4.mp4" $T97 $T98 $T99 $SEC 2>&1 | tee -a "$LOG"; } &
{ [ -f "$V/CH03_S08_rain_v2.mov" ] || PY seasons_s08_v4.py rain "$V/CH03_S08_rain_v2.mov" $T97 $T98 $T99 $SEC 2>&1 | tee -a "$LOG"; } & wait
if [ ! -f "$O/CH03_S08_years_v2.mov" ]; then PY $HF/build_ch03_years_v2.py $T97 $T98 $T99 $SEC
  C=$(for d in ~/.npm/_npx/*/node_modules/hyperframes; do grep -q '"version": "0.10.33"' "$d/package.json" && echo "$d/bin/hyperframes.mjs"; done | head -1)
  (cd $HF/ch03-pages/S08-years-v2 && caffeinate -i node "$C" render -o "$O/CH03_S08_years_v2.mov" --fps 24 --browser-gpu --workers 3 --format mov </dev/null > ../S08-years-v2.log 2>&1); fi
for f in "$V"/CH03_S06_mmhills_long_v1.mp4 "$V"/CH03_S09_door_long_v1.mp4 "$V"/CH03_S08_jail-wall_seasons_v4.mp4 "$V"/CH03_S08_rain_v2.mov "$O"/CH03_S08_years_v2.mov; do say "$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$f" 2>&1) frames ${f##*/}"; done
[ -f "$OUT" ] && { say "there $OUT"; exit; }; W=$(mktemp -d); say "START timing draft"
i=0; for r in "0 125" "125 250" "250 375" "375 600"; do i=$((i+1)); PY build_ch03_timing_draft_v2.py draft "$W/p$i.mp4" $r > "logs/draft2_p$i.log" 2>&1 & done; wait
for i in 1 2 3 4; do tail -1 "logs/draft2_p$i.log" | tee -a "$LOG"; echo "file '$W/p$i.mp4'" >> "$W/l.txt"; done
ffmpeg -v error -n -f concat -safe 0 -i "$W/l.txt" -c copy -movflags +faststart "$OUT" </dev/null; L="$F/03 Storyboard/Chapter III - The Jail - timing list v2.md"; [ -f "$L" ] || PY build_ch03_timing_draft_v2.py list "$L" > logs/draft2_list.log 2>&1
say "DRAFT $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$OUT") frames $OUT"
[ "$(date +%H%M)" \< 0800 ] || { say "no time left for Chapter V's small pieces"; exit; }
say "START Chapter V calendar and pages"
D5="$F/05 Videos/Graphics/CH05 v1/Full graphics"; mkdir -p "$D5"; o="$D5/CH05_S02b_calendar-28-september_v1.mp4"
[ -f "$o" ] || (cd ../../../acv-remotion && caffeinate -i npx --no-install remotion render src/index.ts VEER-CH05-S02b-Calendar "$o" --codec=h264 --crf=14 --color-space=bt709 > ../blender/veerappan/chapter3/logs/ch05_calendar.log 2>&1)
say "CH05 calendar $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$o") frames"
bash $HF/render_ch05_pages_mac.sh 2>&1 | tee -a "$LOG"; say "QUEUE FINAL DONE"
