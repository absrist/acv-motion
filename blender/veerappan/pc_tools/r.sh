# r.sh SCRIPT NAME FRAMES [VAR=VAL ...]
cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; S=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/st; sc=$1; n=$2; f=$3; shift 3
env FB1_RES=${RES:-960x540} "$@" "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -y --python $sc -- $S/$n.blend $S/$n.png ${SMP:-40} "$f" < /dev/null > renders/logs/st_$(basename $n).log 2>&1
grep -E "RENDERED|Error|Traceback|line [0-9]+, in" renders/logs/st_$(basename $n).log | grep -v HIP | sed 's/C:.*scratchpad//' | cut -c1-220
