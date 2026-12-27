O=C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv; M=C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan; L=$M/renders/logs; S="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Cold open v1"; PY=/d/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/.venv/Scripts/python.exe
until grep -q "^BOX 229 " $L/INTRO_S05b_night-walk_boxes_v1.log; do sleep 5; done
powershell -NoProfile -Command "\$p=Get-CimInstance Win32_Process -Filter 'ProcessId=15144'; if (\$p -and \$p.CommandLine -like '*night_h.blend*') { Stop-Process -Id 15144 -Force; 'first worker stopped after box 229' }"
until grep -q "^BOX 432 " $L/INTRO_S05b_night-walk_boxes_v1b.log; do sleep 5; done; sleep 3
cat > $O/finish_boxes.py <<'PYEOF'
import re,json,numpy as np,cv2,shutil,os
O="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/pv/"; L="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/logs/"; D="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Cold open v1/INTRO_S05b_night-walk_boxes_v1/"; J={}
for f,lo,hi in (("INTRO_S05b_night-walk_boxes_v1.log",1,229),("INTRO_S05b_night-walk_boxes_v1b.log",230,432)):
    for l in open(L+f,errors="ignore"):
        m=re.match(r"BOX (\d+) (\[.*\])",l)
        if m and lo<=int(m[1])<=hi: J[m[1]]=json.loads(m[2])
assert len(J)==432,len(J); bad=[n for n in range(1,433) if (lambda i: i is None or i.shape[:2]!=(1080,1920) or i.dtype!=np.uint16)(cv2.imread(O+"night_boxes/raj_%04d.png"%n,-1))]; print("boxes",len(J),"broken",bad); assert not bad
json.dump(J,open(O+"night_boxes/boxes.json","w")); os.makedirs(D,exist_ok=True)
for n in range(1,433): shutil.copyfile(O+"night_boxes/raj_%04d.png"%n,D+"raj_%04d.png"%n)
shutil.copyfile(O+"night_boxes/boxes.json",D+"boxes.json"); print("on S:",len(os.listdir(D)),"files")
PYEOF
$PY -I $O/finish_boxes.py; for n in 1 150 304; do $PY -I $M/figures/head_box_patch_v1.py "$S/INTRO_S05b_night-walk_check" $O/night_boxes $O/night_test $n $n; done; date +%T
