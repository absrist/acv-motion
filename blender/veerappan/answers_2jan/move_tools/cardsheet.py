"""cardsheet.py OUT.jpg COLUMNS name|m:ss.s ... : the film of version 9 at the middle of a card (or at a time), drawn with everything that lies over it; 'all:A-B' = cards number A to B"""
import os,sys,json,cv2,numpy as np
A=sys.argv[1:]; sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
CAP={}
def frame(t):
    k=[k for k in F.B.ORDER if F.B.start(k)<=t+.001][-1]; s=F.B.start(k); SS=F.segs(k); z=next(z for z in SS if s+z[0]-.01<=t<s+z[1]-.01); u=t-s; m=F.T3.parse(z[2])
    v=pic(k,z,u)
    for o in OV(k,SS): v=o.put(v,u)
    return v
def pic(k,z,u):
    c=z[2]; m=F.T3.parse(c)
    if c=="K": return np.full((F.T3.PH,F.T3.PW,3),8,np.uint8)
    if m:
        F.T3.make(m[0]); v=CAP.get(m[0]) or CAP.setdefault(m[0],cv2.VideoCapture(F.T3.wc(m[0]))); n=int(v.get(7)); f=((m[1] or 0)+(u-z[0])*(m[3] or 1)); f=f*24; v.set(1,min(n-1,int(f))); ok,i=v.read(); return i[:F.T3.PH,:F.T3.PW].copy() if ok else np.zeros((F.T3.PH,F.T3.PW,3),np.uint8)
    n=c[2:] if c[:2]=="S:" else c; n=n.split("~")[0].split("=")[0].split("^")[0].split("@")[0]; sh=float(c.split("@")[1].split("*")[0]) if "@" in c and "~" not in c else .5
    f=F.X.STILL.get(n) or F.N.STILL.get(n); i=cv2.imread(f) if f and os.path.exists(f) and f.lower().endswith((".png",".jpg")) else None
    if i is None: i=np.full((F.T3.PH,F.T3.PW,3),60,np.uint8); cv2.putText(i,c[:60],(20,40),0,.7,(200,200,200),1); return i
    if "~" in c: x,y,w=[float(q) for q in c.split("~")[1].split(">")[0].split(",")]; H,W=i.shape[:2]; i=i[int(max(0,(y-w/2))*H):int(min(1,y+w/2)*H),int(max(0,(x-w/2))*W):int(min(1,x+w/2)*W)]
    return cv2.resize(i,(F.T3.PW,F.T3.PH),interpolation=cv2.INTER_AREA)
O={}
def OV(k,SS):
    if k not in O: O[k]=F.T3.overs(k,SS)
    return O[k]
if __name__=="__main__":
    C=F.CARDS; Q=[]; N=[c for c in sorted(C,key=lambda c:c["a"]) if "_shade" not in c["name"] and c["z"]!="R"]
    for a in A[2:]:
        if a[:4]=="all:": x,y=map(int,a[4:].split("-")); Q+=[(c["name"],(c["a"]+min(c["b"],c["a"]+5))/2+.3) for c in N[x:y]]
        elif ":" in a: m,s=a.split(":"); Q.append((a,int(m)*60+float(s)))
        else: Q+=[(c["name"],(c["a"]+c["b"])/2) for c in N if c["name"].startswith(a)]
    n=int(A[1]); w=1920//n; h=w*9//16; R=[]
    for l,t in sorted(Q,key=lambda q:q[1]): i=cv2.resize(frame(t),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,f"{int(t//60)}:{t%60:04.1f} {l}",(6,14),0,.42,(0,0,0),3); cv2.putText(i,f"{int(t//60)}:{t%60:04.1f} {l}",(6,14),0,.42,(120,220,255),1); R.append(i)
    R+=[np.zeros_like(R[0])]*((-len(R))%n); cv2.imwrite(A[0],np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,90]); print(len(Q),A[0])
