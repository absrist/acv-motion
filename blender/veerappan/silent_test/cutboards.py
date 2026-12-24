"""Cuts the GPT boards into named frames (python cutboards.py 16 = only from board 16 on); finds the black lines between the frames; makes 2 contact sheets."""
import glob,os,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from boards import KEYS
D="S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/GPT References/Silent test v1/"; os.makedirs(D+"Frames",exist_ok=True); os.makedirs(D+"Boards",exist_ok=True)
def mid(v,n):          # the darkest thin line near the middle, and its edges
    a,b=int(n*.45),int(n*.55); i=a+int(np.argmin(v[a:b])); t=v[i]+6; l=r=i
    while l>a and v[l-1]<t: l-=1
    while r<b and v[r+1]<t: r+=1
    return (l,r) if r-l<24 else (i-3,i+3)
F=[]; FROM=int(sys.argv[1]) if len(sys.argv)>1 else 0
for n,k in enumerate(KEYS):
    if n<FROM: continue
    p=os.path.expanduser(f"~/Downloads/GPT_VEER_silent_board_{n:02d}.png"); q=D+f"Boards/GPT_VEER_silent_board_{n:02d}.png"
    if os.path.exists(p) and not os.path.exists(q): shutil.copy2(p,q)
    im=Image.open(q).convert("RGB"); a=np.asarray(im).astype(float).max(2); h,w=a.shape
    cl,cr=mid(np.percentile(a,90,axis=0),w); rl,rr=mid(np.percentile(a,90,axis=1),h)
    for j,(x0,y0,x1,y1) in enumerate(((0,0,cl,rl),(cr+1,0,w,rl),(0,rr+1,cl,h),(cr+1,rr+1,w,h))):
        c=im.crop((x0+3,y0+3,x1-3,y1-3)); W,H=c.size; t=W*9/16
        if H>t: c=c.crop((0,int((H-t)/2),W,int((H+t)/2)))
        else: g=H*16/9; c=c.crop((int((W-g)/2),0,int((W+g)/2),H))
        f=D+f"Frames/GPT_{k[j]}_v1.png"; c.save(f); F.append((k[j],f,c.size))
    print(n,(cl,cr),(rl,rr),end=" | ")
print(); print(len(F),min(x[2] for x in F))
ft=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",15)
for s in range(0 if FROM else 2):
    o=Image.new("RGB",(1600,8*229)); d=ImageDraw.Draw(o)
    for i,(k,f,_) in enumerate(F[s*32:s*32+32]): x,y=(i%4)*400,(i//4)*229; o.paste(Image.open(f).resize((400,225)),(x,y)); d.text((x+6,y+4),k,font=ft,fill="yellow")
    o.save(os.path.dirname(os.path.abspath(__file__))+f"/gpt_sheet{s+1}.jpg",quality=86)
