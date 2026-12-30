#!/bin/bash
# on battery under 14 % my render stops; queue_mac.sh waits and goes on by itself when the power is back (Mac, 30 Dec 2026)
low=0
while true; do b=$(pmset -g batt); if echo "$b" | grep -q "AC Power"; then [ $low = 1 ] && echo "$(date +%H:%M) wall power is back"; low=0; else p=$(echo "$b" | grep -oE '[0-9]+%' | tr -d %); if [ "$p" -lt 14 ] && [ $low = 0 ]; then pkill -f "MacOS/Blender -b -y .*Blender/(Queue|Chapter)"; low=1; echo "$(date +%H:%M) battery $p %: render paused"; fi; fi; sleep 60; done
