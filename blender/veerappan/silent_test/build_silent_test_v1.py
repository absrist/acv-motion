"""The silent test of the whole film (user, 25 Dec: "Lets do this first. I wanna know this."): stills with a slow push, every line typed below at speaking pace, the running time beside it. No sound.
  python -I build_silent_test_v1.py plan                 lengths, pictures that stand too long
  python -I build_silent_test_v1.py grab                 takes every picture into cache/
  python -I build_silent_test_v1.py sheets               contact sheets: each picture with its line
  python -I build_silent_test_v1.py part <Part>          renders parts/<Part>.mp4 (1280x720, 24 fps)
Every part gets the same treatment, also the finished chapters, so no part wins because it already moves."""
import os,re,subprocess,sys,hashlib
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); os.chdir(H)
import film as F, pictures as X
import cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
FF="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; W,HH,FPS=1280,720,24; PW,PH=1040,585; BW,BH=1300,731; C=H+"/cache/"; GP=X.R+"03 Storyboard/GPT References/Silent test v1/Frames/GPT_"
PARTS=H+"/parts"; SHEETS=H+"/sheets"; os.makedirs(C,exist_ok=True); os.makedirs(PARTS,exist_ok=True); SPW=60/92
NAME={"Open":("","COLD OPEN"),"I":("I","THE CASSETTE"),"II":("II","THE HUT"),"III":("III","THE JAIL"),"IV":("IV","THE PETITION"),"V":("V","THE NEW MOON"),"VI":("VI","THE MOUSTACHE"),"VII":("VII","THE MEDALLION"),"VIII":("VIII","THE VERDICT"),"IX":("IX","THE MINISTER"),"X":("X","THE NORTHERN STAR"),"XI":("XI","THE CATARACT"),"XII":("XII","THE AMBULANCE"),"End":("","THE GRAVE")}
ORDER=list(NAME)
def timed(k):                                   # [(start, end, text or None, section)]
    L=F.P[k]; out=[]
    if k=="I":                                  # the approved cut decides: each scene has its own window
        t=open(F.c.D+F.c.F["I"]+".md",encoding="utf8").read(); s=lambda m:int(m.split(":")[0])*60+int(m.split(":")[1])
        win={a:(s(b),s(c)) for a,b,c in re.findall(r"^## (\S+) .*?\((\d+:\d\d) to (\d+:\d\d)\)",t,re.M)}
        secs=[]; [secs.append(x[0]) for x in L if x[0] not in secs]
        for i,q in enumerate(secs):
            a,b=win[q]; b=win[secs[i+1]][0] if i+1<len(secs) else 384; it=[x for x in L if x[0]==q]; z=(b-a)/sum(x[2] for x in it); z=min(z,.86); t0=a
            for x in it: out.append((t0,t0+x[2]*z,x[1],q)); t0+=x[2]*z
            if t0<b-.05: out.append((t0,b,None,q))
        return out
    D=F.length(k); w=sum(x[2] for x in L); t0=0
    for x in L: out.append((t0,t0+x[2]*D/w,x[1],x[0])); t0+=x[2]*D/w
    return out
def segs(k):                                    # a picture that stands longer than 13.5 s gets a second framing at a line in the middle
    T=[x[0] for x in timed(k) if x[2]]; out=[]
    def cut(a,b,p,l,tight):
        m=[t for t in T if a+4<t<b-4]
        if b-a>13.5 and m and p[:2]!="T:" and p!="K":
            t=min(m,key=lambda q:abs(q-(a+b)/2)); cut(a,t,p,l,tight); cut(t,b,p,next(x[2] for x in timed(k) if x[0]==t),not tight)
        else: out.append((a,b,p+("^" if tight else ""),l))
    for s in segs0(k): cut(*s,False)
    return out
def segs0(k):
    T=timed(k); E=T[-1][1]
    if k=="I":
        c=X.CH1; return [(a,(c[i+1][0] if i+1<len(c) else E),f"C@{b}",next((x[2] for x in T if x[2] and x[1]>a+.5),"")) for i,(a,b) in enumerate(c)]
    p=X.PIC[k]; st=[0]; last=-1; line=[""]
    for q,_ in p[1:]:
        if q[0]=="#": n=next(i for i,x in enumerate(T) if x[3]==q[1:] and i>last)
        else:
            m=[i for i,x in enumerate(T) if x[2] and i>last and x[2].startswith(q)]; assert m,(k,q); n=m[0]
        assert n>last; last=n; st.append(T[n][0]); line.append(T[n][2] or "(no words)")
    line[0]=next(x[2] for x in T if x[2])
    return [(a,(st[i+1] if i+1<len(st) else E),p[i][1],line[i]) for i,a in enumerate(st)]
key=lambda p:C+hashlib.md5(p.encode()).hexdigest()[:12]+".png"
def dur(f):
    v=cv2.VideoCapture(f); assert v.isOpened(),f; n=v.get(7)/v.get(5); v.release(); return n
def fit(im,z=1,cx=.5,cy=.5,blur=0):
    h,w=im.shape[:2]; r=16/9; cw,ch=(w,w/r) if w/h<r else (h*r,h); cw/=z; ch/=z; x=min(max(w*cx-cw/2,0),w-cw); y=min(max(h*cy-ch/2,0),h-ch)
    im=im[int(y):int(y+ch),int(x):int(x+cw)]; im=cv2.resize(im,(BW,BH),interpolation=cv2.INTER_AREA if im.shape[1]>BW else cv2.INTER_CUBIC)
    return cv2.GaussianBlur(im,(0,0),blur) if blur else im
FT=lambda n,s:ImageFont.truetype(H+"/"+n,s)
def grab(p):
    o=key(p)
    if os.path.exists(o): return
    if p[-1]=="^": grab(p[:-1]); cv2.imwrite(o,fit(cv2.imread(key(p[:-1])),1.32,.5,.52)); return
    if p=="K": im=np.zeros((BH,BW,3),np.uint8)
    elif p[:2]=="T:":
        r=np.random.default_rng(3); im=np.clip(np.full((BH,BW,1),12)+r.normal(0,2.2,(BH,BW,1)),0,255).astype(np.uint8).repeat(3,2); i=Image.fromarray(im); d=ImageDraw.Draw(i); L=p[2:].split("|"); f=FT("SpecialElite-Regular.ttf",58 if max(map(len,L))<24 else 48); y=BH/2-(len(L)-1)*45
        for l in L: d.text((BW/2,y),l,font=f,fill=(222,220,210),anchor="mm"); y+=90
        im=np.asarray(i)[:,:,::-1]
    elif p[:2]=="G:":
        m=re.match(r"G:([a-z_0-9]+)(?:\*([\d.]+),([\d.]+),([\d.]+))?(?:~(\d+))?$",p); assert m,p; a=[float(q) if q else None for q in m.groups()[1:]]
        im=fit(cv2.imread(GP+m[1]+"_v1.png"),*( [a[0],a[1],a[2]] if a[0] else [1,.5,.5]),blur=a[3] or 0)
    elif p[:2]=="S:": im=fit(np.asarray(Image.open(X.STILL[p[2:]]).convert("RGB"))[:,:,::-1])
    else:
        n,t=p.split("@"); 
        if n in "OC": f=[X.R+"10 Exports/Review Drafts/"+("Veerappan_cold_open_cut_v2_720p.mp4" if n=="O" else "CH01-FB1_joined_cut_v3_720p.mp4")]; t=min(float(t),dur(f[0])-.3)
        else: f=X.CLIP[n]; t=float(t)*(dur(f[0])-.2)
        cmd=[FF,"-v","error","-y"]
        for i,q in enumerate(f): cmd+=["-ss",f"{min(t,dur(q)-.15):.3f}","-i",q]
        fc="[0:v]scale=1300:732:in_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=gbrp[b0]"
        for i in range(1,len(f)): fc+=f";[{i}:v]scale=1300:732:in_color_matrix=bt709,format=gbrap[l{i}];[b{i-1}][l{i}]overlay=format=gbrp[b{i}]"
        subprocess.run(cmd+["-filter_complex",fc,"-map",f"[b{len(f)-1}]","-frames:v","1",o[:-4]+"_t.png"],check=True); im=cv2.imread(o[:-4]+"_t.png")[:731]
    cv2.imwrite(o,im)
def wrap(t,f,w):
    L=[""]
    for q in t.split(" "):
        n=(L[-1]+" "+q).strip()
        if f.getlength(n)<=w: L[-1]=n
        else: L.append(q)
    return L
clean=lambda t:t.replace("₹","Rs ").replace("’","'")
def start(k): return sum(F.length(q) if q!="I" else 384 for q in ORDER[:ORDER.index(k)])
def render(k):
    T=timed(k); S=segs(k); D=T[-1][1]; a0=start(k); n0,n1=round(a0*FPS),round((a0+D)*FPS); im=[cv2.imread(key(s[2])) for s in S]; ft=FT("CourierPrime-Bold.ttf",30); fs=FT("CourierPrime-Bold.ttf",26); fr=FT("SpecialElite-Regular.ttf",38); fl=FT("CourierPrime-Bold.ttf",13); ftm=FT("CourierPrime-Bold.ttf",22); ch,nm=NAME[k]
    pr=subprocess.Popen([FF,"-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{HH}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709","-c:v","libx264","-preset","veryfast","-crf","21","-g","48","-threads","3","-movflags","+faststart",PARTS+f"/{k}.mp4"],stdin=subprocess.PIPE)
    def view(i,t):
        a,b=S[i][:2]; u=min(max((t-a)/max(b-a,.1),0),1); amt=min(.05,.0045*(b-a)); z=1+amt*(u if i%2==0 else 1-u); s=PW/BW*z; return cv2.warpAffine(im[i],np.float32([[s,0,PW/2-BW/2*s],[0,s,PH/2-BH/2*s]]),(PW,PH),flags=cv2.INTER_LINEAR)
    p=Image.new("RGB",(120,20),(0,0,0)); ImageDraw.Draw(p).text((60,10),"sketch",font=fl,fill=(105,108,106),anchor="mm"); sk=np.asarray(p)[:,:,::-1]
    base=np.zeros((HH,W,3),np.uint8); i=Image.fromarray(base); d=ImageDraw.Draw(i)
    if ch: d.text((60,40),ch,font=fr,fill=(150,152,150),anchor="mm")
    y=72 if ch else 34
    for l in wrap(nm,fl,112): d.text((60,y),l,font=fl,fill=(110,112,110),anchor="mm"); y+=17
    base=np.asarray(i).copy(); si=ti=0; ltxt=None; strip=None; lsec=None; tm=None
    card=None
    if ch:
        i=Image.new("L",(PW,PH),0); d=ImageDraw.Draw(i); d.text((PW/2,PH-118),ch,font=FT("SpecialElite-Regular.ttf",54),fill=255,anchor="mm"); d.text((PW/2,PH-66),nm,font=FT("SpecialElite-Regular.ttf",34),fill=255,anchor="mm"); m=np.asarray(i).astype(np.float32)/255; sh=cv2.GaussianBlur(m,(0,0),7)*1.6; card=(m[...,None],np.clip(sh,0,.8)[...,None])
    for n in range(n0,n1):
        t=n/FPS-a0
        while si+1<len(S) and t>=S[si+1][0]: si+=1
        while ti+1<len(T) and t>=T[ti+1][0]: ti+=1
        v=view(si,t); e=t-S[si][0]
        if si and e<.35: q=e/.35; v=cv2.addWeighted(v,q,view(si-1,t),1-q,0)
        if card is not None and t<3.6:
            q=min(1,t/.5,(3.6-t)/.6); f=v.astype(np.float32)*(1-card[1]*q); v=(f*(1-card[0]*q)+np.float32([210,220,222])*card[0]*q).astype(np.uint8)
        fr_=base.copy(); fr_[0:PH,120:120+PW]=v
        # the line: typed over 80% of its time, stays through the pause after it
        j=ti
        while j>0 and T[j][2] is None: j-=1
        x=T[j]
        if x[2] and not(T[ti][2] is None and t-x[1]>2.6):
            tx=clean(x[2]); u=min(1,(t-x[0])/max(.4,(x[1]-x[0])*.8)); c=max(1,round(len(tx)*u)); kk=(j,c)
            if kk!=ltxt:
                f=ft if len(wrap(tx,ft,1100))<3 else fs; L=wrap(tx,f,1140); p=Image.new("RGB",(W,HH-PH),(0,0,0)); d=ImageDraw.Draw(p); lh=38; y=(HH-PH)/2-(len(L)-1)*lh/2; r=c
                for l in L:
                    if r<=0: break
                    x0=W/2-f.getlength(l)/2; d.text((x0,y),l[:r],font=f,fill=(232,230,222),anchor="lm"); r-=len(l)+1; y+=lh
                strip=np.asarray(p)[:,:,::-1]; ltxt=kk
            fr_[PH:]=strip
        s=int(n/FPS)
        if s!=lsec:
            p=Image.new("RGB",(120,40),(0,0,0)); ImageDraw.Draw(p).text((60,20),f"{s//3600}:{s//60%60:02d}:{s%60:02d}",font=ftm,fill=(255,212,154),anchor="mm"); tm=np.asarray(p)[:,:,::-1]; lsec=s
        fr_[20:60,W-120:]=tm
        if S[si][2][:2]=="G:": fr_[62:82,W-120:]=sk
        pr.stdin.write(fr_.tobytes())
    pr.stdin.close(); assert pr.wait()==0; print(k,"frames",n1-n0,flush=True)
def main():
    a=sys.argv[1]
    if a=="plan":
        for k in ORDER:
            S=segs(k); print(f"{k:5} {F.c.mm(start(k))} + {F.c.mm(timed(k)[-1][1])}  {len(S)} pictures, longest:",[(round(b-c),p,l[:28]) for c,b,p,l in sorted(S,key=lambda s:s[0]-s[1])[:3]],"shortest",round(min(s[1]-s[0] for s in S),1))
        bad={ch for k in ORDER for x in timed(k) if x[2] for ch in clean(x[2]) if ord(ch)>126}; print("unusual letters:",bad)
    if a=="grab":
        from concurrent.futures import ThreadPoolExecutor
        A=sorted({s[2] for k in ORDER for s in segs(k)}); list(ThreadPoolExecutor(8).map(grab,A)); print(len(A),"pictures")
    if a=="sheets":
        f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13); os.makedirs(SHEETS,exist_ok=True)
        for k in (sys.argv[2:] or ORDER):
            S=segs(k); n=6; o=Image.new("RGB",(n*266,((len(S)+n-1)//n)*186),(0,0,0)); d=ImageDraw.Draw(o)
            for i,(s,e,p,l) in enumerate(S): x,y=(i%n)*266,(i//n)*186; o.paste(Image.open(key(p)).resize((262,147)),(x,y)); d.text((x+2,y+149),f"{i} {e-s:.0f}s {p[:24]}",font=f,fill=(255,210,90)); d.text((x+2,y+165),l[:42],font=f,fill=(230,230,230))
            o.save(SHEETS+f"/{k}.jpg",quality=84)
    if a=="part": render(sys.argv[2])
    if a=="join":
        f=open(PARTS+"/list.txt","w"); f.write("".join(f"file '{k}.mp4'\n" for k in ORDER)); f.close(); subprocess.run([FF,"-v","error","-y","-f","concat","-safe","0","-i",PARTS+"/list.txt","-c","copy","-movflags","+faststart",sys.argv[2]],check=True)
if __name__=="__main__": main()
