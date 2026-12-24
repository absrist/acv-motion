#!/bin/bash
# After the forest road: Chapter III's last layers (dates, years, counter, 4 calendars, dust), then the timing draft with the real clips. A finished file is never made again. (24 Dec, PC's message of 22:19)
cd "$(dirname "$0")"; F="$HOME/ACViO/Veerappan - The Man The Forest Hid"; D="$F/10 Exports/Review Drafts"; O="$F/05 Videos/Graphics/CH03 v1/Overlays"; LOG="$PWD/logs/long.log"; X="${1:-1}"
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }; PY() { uv run --offline -q --with numpy --with pillow --with opencv-python-headless python -I "$@"; }
while ps -axo command | grep -q "^[^ ]*Blender -b\|^bash queue_ch03_v[2345]"; do sleep 5; done
say "START last layers"; bash ../../../hf-veerappan/render_ch03_dates_mac.sh 2>&1 | tee -a "$LOG"; [ -f "$O/CH03_S04_dust_v1.mov" ] || PY dust_layer_s04.py "$O/CH03_S04_dust_v1.mov" 2>&1 | tee -a "$LOG"
OUT="$D/CH03_timing_draft_v$X.mp4"; [ -f "$OUT" ] && { say "there $OUT"; exit; }; W=$(mktemp -d); say "START timing draft"
i=0; for r in "0 125" "125 250" "250 375" "375 600"; do i=$((i+1)); caffeinate -i uv run --offline -q --with numpy --with pillow --with opencv-python-headless python -I build_ch03_timing_draft_v1.py draft "$W/p$i.mp4" $r > "logs/draft_p$i.log" 2>&1 & done; wait
for i in 1 2 3 4; do tail -1 "logs/draft_p$i.log" | tee -a "$LOG"; echo "file '$W/p$i.mp4'" >> "$W/l.txt"; done
ffmpeg -v error -n -f concat -safe 0 -i "$W/l.txt" -c copy -movflags +faststart "$OUT" </dev/null; PY build_ch03_timing_draft_v1.py list "$F/03 Storyboard/Chapter III - The Jail - timing list v2.md" > logs/draft_list.log 2>&1
say "DRAFT $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$OUT") frames $OUT"
