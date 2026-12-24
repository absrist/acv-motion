#!/bin/bash
# snap.sh <project> <sheet.jpg> <cols> <cellw> t1 t2 ...   frames in parallel, then one sheet
export PATH="/c/Program Files/nodejs:$PATH" HYPERFRAMES_TELEMETRY_DISABLED=1; CL=C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs
P=$1; OUT=$2; C=$3; W=$4; shift 4; cd /c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-kk/$P || exit 1; rm -rf snap_*; a=("$@"); k=0
for ((i=0;i<${#a[@]};i+=7)); do node $CL snapshot --no-end -o snap_$k --at "$(IFS=,; echo "${a[*]:i:7}")" > snap_$k.log 2>&1 & k=$((k+1)); [ $((k%4)) = 0 ] && wait; done; wait
/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/lemo-opuscar/.venv/Scripts/python.exe - "$OUT" $C $W <<'P'
import sys,glob,re
from PIL import Image,ImageDraw,ImageFont
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=[]
for p in glob.glob('snap_*/**/*.png',recursive=True):
    m=re.findall(r'(\d+(?:\.\d+)?)s',p.replace('\\','/').split('/')[-1]); 
    if m: f.append((float(m[-1]),p))
f.sort(); ims=[]
for t,p in f:
    im=Image.open(p).convert('RGB'); im=im.resize((w,round(im.height*w/im.width))); d=ImageDraw.Draw(im); d.rectangle([0,0,64,18],fill='black'); d.text((3,1),f'{t:.1f}',fill='yellow',font=ImageFont.truetype('arial.ttf',15)); ims.append(im)
if not ims: print('no frames',glob.glob('snap_*/*')[:5]); raise SystemExit
h=ims[0].height; S=Image.new('RGB',(c*(w+4),-(-len(ims)//c)*(h+4)))
for k,i in enumerate(ims): S.paste(i,(k%c*(w+4),k//c*(h+4)))
S.save(out,quality=88); print(len(ims),'frames',S.size)
P
