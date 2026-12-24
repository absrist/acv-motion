#!/bin/bash
# Chapter III's pages, black cards and layers (build_ch03_pages_v1.py), one after another. NOT while a Blender render runs. A finished file is never made again.
cd "$(dirname "$0")/ch03-pages"; O="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/CH03 v1"; mkdir -p "$O/Pages" "$O/Overlays"
C=$(for d in ~/.npm/_npx/*/node_modules/hyperframes; do grep -q '"version": "0.10.33"' "$d/package.json" && echo "$d/bin/hyperframes.mjs"; done | head -1)
one() { page=$1; out=$2; n=$3; shift 3; [ -f "$out" ] && { echo "there $out"; return; }
  (cd "$page" && caffeinate -i node "$C" render -o "$out" --fps 24 --browser-gpu --workers 3 "$@" </dev/null >"../$page.log" 2>&1); f=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$out" 2>/dev/null)
  [ "$f" = "$n" ] && echo "OK $page $f" || echo "BAD $page: $f frames, wanted $n"; }
P() { one "$1" "$O/Pages/CH03_$2_v1.mp4" $3 --crf 14; }; L() { one "$1" "$O/Overlays/CH03_$2_v1.mov" $3 --format mov; }
P S02b-ambush S02b_ambush_page 384; P S02b-again S02b_again_page 312; P S05b-two-sides S05b_two-sides_page 360; P S07e-punished S07e_punished_page 552; P S08b-tada S08b_tada_page 504; P S12-answer S12_answer_page 624
P S07b-answer S07b_answer_black 624; P S07d-the-dead S07d_66-lights_black 384; P S10-landmine S10_50-lights_black 312; P S16-delhi S16_29-august_black 240
L S00-chapter S00_chapter-card 240; L S12-day S12_day-8 624; L S07a-heard S07a_243-heard 192; L S09-people S09_51-people 432
