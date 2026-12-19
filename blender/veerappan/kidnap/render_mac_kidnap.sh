#!/bin/bash
# Mac lane for the Veerappan kidnap-route plates (2026-12-19; user: "ask MAC to take 70% of the load as it can do a
# bit faster"). The Mac renders every plate from frame 1 forwards (Metal); the PC goes from the last frame
# backwards and stops at its 30 % while the Mac is working. push_frames_kidnap.py copies the Mac's frames to the
# PC's S: folder, marks the frames the PC already has (.pc) so they're skipped, and keeps a heartbeat file there.
# Before each plate the lane reads the PC's plates/SHA256SUMS.txt over ssh and copies the .blend from the PC unless
# the local copy already matches (a plate the PC is still rebuilding has no line yet: the lane waits). So the night
# plates rebuilt with street lamps (00:50) are picked up by themselves; no copying by hand.
# The .blend files live OUTSIDE the synced motion folder: ~/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/kidnap/
HERE="$(cd "$(dirname "$0")" && pwd)"
# KIDNAP_VER=v2 (CH10 redo, 2026-12-19): plates from the PC's plates_v2/, a local copy in kidnap_v2/, frames in <plate>_v2/frames.
# A plate spec is name:frames[:samples] (samples default 48), e.g. KIDNAP_PLATES="K01_descent_night:480:96".
VER="${KIDNAP_VER:-v1}"
if [ "$VER" = "v1" ]; then PDIR=plates; LOC=kidnap; else PDIR="plates_$VER"; LOC="kidnap_$VER"; fi
BL="$HOME/Documents/ACV-CLAUDE-Tools/blender-local/veerappan/$LOC"
PCK="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/kidnap/$PDIR"
FILM="$HOME/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/CH10 kidnap plates"
mkdir -p "$HERE/renders/logs"; LOG="$HERE/renders/logs/render_mac_kidnap.log"   # renders/ is not synced: a log in the synced folder blocked the motion sync (2026-12-19)
mkdir -p "$BL"
fetch() {
  local want have
  want=$(ssh -o ConnectTimeout=10 acv-pc "Get-Content '$PCK/SHA256SUMS.txt'" 2>/dev/null | tr -d '\r' | grep "[ *]$1.blend$" | cut -d' ' -f1)
  [ -n "$want" ] || return 1
  have=$(shasum -a 256 "$BL/$1.blend" 2>/dev/null | cut -d' ' -f1)
  if [ "$want" != "$have" ]; then
    echo "$(date '+%d %b %H:%M:%S') copying $1 from the PC" >> "$LOG"
    scp -q "acv-pc:$PCK/$1.blend" "$BL/$1.blend.part" && mv "$BL/$1.blend.part" "$BL/$1.blend"
    have=$(shasum -a 256 "$BL/$1.blend" 2>/dev/null | cut -d' ' -f1)
  fi
  [ "$want" = "$have" ]
}
# KIDNAP_PLATES="K06_erode_dusk:480 K07_release_night:720 ..." picks other plates (2026-12-19 east plates); KIDNAP_DEADLINE
# (epoch seconds) = stop waiting for a plate that has no SHA256SUMS line by then and skip it.
PLIST="${KIDNAP_PLATES:-K03_drift_day K01_descent_night K02_walk_night}"
for spec in $PLIST; do
  p=${spec%%:*}; smp=$(echo "$spec" | cut -s -d: -f3); smp=${smp:-48}
  until fetch "$p"; do
    if [ -n "$KIDNAP_DEADLINE" ] && [ "$(date +%s)" -ge "$KIDNAP_DEADLINE" ]; then echo "$(date '+%d %b %H:%M:%S') deadline: skipping $p" >> "$LOG"; continue 2; fi
    echo "$(date '+%d %b %H:%M:%S') waiting for $p (the PC is rebuilding it)" >> "$LOG"; sleep 120; done
  out="$FILM/${p}_${VER}/frames"; mkdir -p "$out"
  echo "$(date '+%d %b %H:%M:%S') render $p ($VER, $smp samples)" >> "$LOG"
  /Applications/Blender.app/Contents/MacOS/Blender -b "$BL/$p.blend" --python "$HERE/render_plate.py" -- "$out" all "$smp" >> "$HERE/renders/logs/blender_mac_kidnap.log" 2>&1
  echo "$(date '+%d %b %H:%M:%S') blender exit $? $p" >> "$LOG"
done
echo "$(date '+%d %b %H:%M:%S') MAC LANE DONE" >> "$LOG"
