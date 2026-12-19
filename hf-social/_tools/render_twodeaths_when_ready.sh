#!/usr/bin/env bash
# Two Deaths reel (2026-12-19, PC): wait for the 10 LTX take-A clips, then rebuild and render the reel + Short v1.
# Log: hf-social/acvio-twodeaths/renders/when_ready.log
set -u
T2V=/d/Comfy-Desktop/ComfyUI-Shared/output/twodeaths/t2v
HS=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-social
CLI=/c/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1 PYTHONIOENCODING=utf-8
mkdir -p $HS/acvio-twodeaths/renders
LOG=$HS/acvio-twodeaths/renders/when_ready.log
SHOTS="S01_tashkent_dacha_night S03_montblanc_storm_night S04_reactor_hall_1960s S09_guesthouse_corridor S11_highway_rain_1977 S12_records_room S14_bossons_glacier_dawn S16_alps_night_clouds BG_frost_window BG_dark_files_desk"
while :; do
  n=0; for s in $SHOTS; do ls $T2V/TD_${s}_takeA_raw_*.mp4 >/dev/null 2>&1 && n=$((n+1)); done
  echo "$(date +%H:%M) take A clips: $n/10" >> $LOG
  [ $n -ge 10 ] && break
  sleep 120
done
sleep 60   # let the last file finish writing
cd $HS/_tools
for v in follow subscribe; do python -I build_twodeaths_reel.py $v >> $LOG 2>&1; done
for p in acvio-twodeaths acvio-twodeaths-short; do
  cd $HS/$p && node $CLI render -o renders/${p}_v1.mp4 --fps 24 --crf 16 --browser-gpu >> $LOG 2>&1
  echo "$(date +%H:%M) rendered $p: $(ls -la renders/${p}_v1.mp4 2>&1)" >> $LOG
done
echo DONE >> $LOG
