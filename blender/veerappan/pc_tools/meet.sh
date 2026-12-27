# the workers go towards each other; when 2 meet, both stop. Only my own Blender processes, found by their own folder names
O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; L=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/logs; P=$L/INTRO_S05b_night-walk_boxes
last() { grep "^BOX" $P"_$1.log" 2>/dev/null | tail -1 | tr -d '\r' | awk '{print $2}'; }
stop() { powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"name='blender.exe'\" | Where-Object { \$_.CommandLine -like '*night_h.blend*' -and \$_.CommandLine -like '*$1*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force; 'stopped ' + \$_.ProcessId }"; }
until [ "$(last v1c)" -le "$(( $(last v1) + 1 ))" ]; do sleep 2; done; echo "met: up $(last v1), down $(last v1c)"; stop ' 1,2,3,4,'; stop night_boxes_gpu; date +%T
if [ "$(last v1b)" -lt 425 ]; then
VEER_GPU=1 NOCROP=1 "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -t 8 -b $O/night_h.blend -y --python $O/headcrop.py -- $O/night_boxes_gpu/raj_ ACV_fig_rajkumar 96 .30 $(seq -s, 432 -1 330) < /dev/null > $P"_v1d.log" 2>&1 &
until [ -n "$(last v1d)" ] && [ "$(last v1d)" -le "$(( $(last v1b) + 1 ))" ] || [ "$(last v1b)" = 432 ]; do sleep 2; done; echo "met: up $(last v1b), down $(last v1d)"; stop ' 230,231,'; stop night_boxes_gpu
else until [ "$(last v1b)" = 432 ]; do sleep 2; done; fi
date +%T
