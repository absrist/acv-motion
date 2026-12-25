import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
S="S:/ACViO/Veerappan - The Man The Forest Hid/"; F="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan/ch01-blender/assets/fonts/"
c=cv2.VideoCapture(S+"10 Exports/Review Drafts/Veerappan_cold_open_cut_v2.mp4"); c.set(1,int(126*24)); ok,P=c.read(); print(P.shape)
P=cv2.resize(P,(1920,1080),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
W,H=1920,1080; rng=np.random.default_rng(4)
def text(s,font,size,cx,cy,track=0,stretch=1.0):
    f=ImageFont.truetype(F+font,size); im=Image.new('L',(W*2,H)); d=ImageDraw.Draw(im)
    adv=[f.getlength(ch)+track for ch in s]; x=W-(sum(adv)-track)/2
    for ch,a in zip(s,adv): d.text((x,H/2),ch,255,f,anchor='ls'); x+=a
    b=im.getbbox(); im=im.crop(b); im=im.resize((round(im.width*stretch),im.height),3); o=Image.new('L',(W,H)); o.paste(im,(round(cx-im.width/2),round(cy-im.height/2))); return np.asarray(o,np.float32)/255
bl=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
def grain(a,k=.10):
    g=rng.normal(0,1,(H,W)).astype(np.float32); return np.clip(a+(bl(g,.7)*k*.14)[...,None],0,1)
y,x=np.mgrid[0:H,0:W]; r=np.hypot((x-W/2)/W,(y-H/2)/H); 
hexc=lambda h: np.array([int(h[i:i+2],16) for i in (5,3,1)],np.float32)/255
off=hexc('#F2F0E9'); grey=hexc('#A8AAA5'); gold=hexc('#FFD49A')
SUB="THE MAN THE FOREST HID"
def over(a,m,col,k=1): return a*(1-(m*k)[...,None])+col*(m*k)[...,None]
# A: typed, over the whole forest, the farm's lamp still on
a=P*(1-.45*np.exp(-(((x-960)/620)**2+((y-540)/190)**2))[...,None])
m=text("VEERAPPAN","SpecialElite-Regular.ttf",170,960,520,track=18); s=text(SUB,"CourierPrime-Bold.ttf",30,960,640,track=13)
a=a*(1-.55*np.clip(bl(m,16)*1.6,0,1)[...,None]); a=over(a,m,off,.96); a=over(a,s,grey,.95); A=grain(a)
# B: the forest closes over the name from below, along a ragged tree line
def noise(sc,seed):
    g=np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32); g=bl(g,sc); return g/g.std()
m=text("VEERAPPAN","SpecialElite-Regular.ttf",236,960,505,track=6)
lum=cv2.cvtColor(P,cv2.COLOR_BGR2GRAY); tex=np.clip(lum/np.maximum(bl(lum,14),.02),.3,2)
line=560+16*noise(60,1)[540]+9*noise(18,2)[540]+4*noise(5,3)[540]          # height of the tree tops, across the picture
fine=.55*noise(1.1,5)+.75*noise(2.6,6)+.55*noise(6,7)                        # leaf-sized grain, so the edge is made of tree tops, not of blur
depth=(y-line[None,:])/58; vis=np.clip((.5-depth+fine*.34)*3.2,0,1); vis[(y-line[None,:])<-70]=1; vis[(y-line[None,:])>78]=0
b=P*(1-.40*np.exp(-(((x-960)/680)**2+((y-480)/170)**2))[...,None])
b=b*(1-.55*np.clip(bl(m*vis,16)*1.6,0,1)[...,None])
shade=1-.45*np.clip((y-line[None,:]+60)/90,0,1)                                 # the letters get darker where the trees shade them
b=b*(1-(m*vis*.97)[...,None])+off*(m*vis*shade*.97)[...,None]
s=text(SUB,"CourierPrime-Bold.ttf",30,960,705,track=13); b=over(b,s,grey,.95); B=grain(b)
# C: his name written across the forest, the way a map names a mountain range
def arc(s,font,size,x0,x1,yc,bow):
    f=ImageFont.truetype(F+font,size*2); o=np.zeros((H,W),np.float32); n=len(s)
    for i,ch in enumerate(s):
        u=i/(n-1); cx=x0+(x1-x0)*u; cy=yc+bow*(2*u-1)**2*1.0-bow; ang=-np.degrees(np.arctan(4*bow*(2*u-1)/(x1-x0)))
        im=Image.new('L',(size*5,size*5)); ImageDraw.Draw(im).text((size*2.5,size*2.5+size*.62),ch,255,f,anchor='ms'); im=im.rotate(ang,Image.BICUBIC).resize((round(size*2.5),)*2,Image.LANCZOS)
        g=np.asarray(im,np.float32)/255; h=g.shape[0]; X,Y=round(cx-h/2),round(cy-h/2); o[Y:Y+h,X:X+h]=np.maximum(o[Y:Y+h,X:X+h],g)
    return o
m=arc("VEERAPPAN","CourierPrime-Bold.ttf",118,250,1670,520,22)
c_=P*1.12; c_=c_*(1-.5*np.clip(bl(m,12)*1.7,0,1)[...,None]); c_=over(c_,m,off,.93)
s=text(SUB,"CourierPrime-Bold.ttf",28,960,668,track=13); c_=over(c_,s,grey,.95); C=grain(c_)
for n,i in zip("ABC",(A,B,C)): cv2.imwrite(f"title/title_{n}.png",(np.clip(i,0,1)*255).round().astype(np.uint8))
cv2.imwrite("title/sheet.jpg",np.vstack([cv2.resize(cv2.imread(f"title/title_{n}.png"),(1440,810),interpolation=cv2.INTER_AREA) for n in "ABC"]),[1,92])
