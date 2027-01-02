# change and light per picture of a clip: uv run --offline -q --with numpy python -I join.py FILE FROM TO   (pictures count from 1; prints uneven ones too)
import sys, subprocess, numpy as np
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); W,H=960,540
r=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"select='between(n,{a-1},{b-1})',scale={W}:{H}","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"],stdout=subprocess.PIPE).stdout
v=np.frombuffer(r,np.uint8).reshape(-1,H,W,3); c=[]; out=[]
for i in range(1,len(v)):
    d=np.abs(v[i].astype(np.int16)-v[i-1]).mean(); c.append((a+i,d)); out.append(f"{a+i} change {d:.3f} light {v[i].mean():.2f}")
if len(out)<=60: print(" | ".join(out))
u=sorted(((c[i][1]/max(.05,(c[i-1][1]+c[i+1][1])/2),c[i][0],c[i][1]) for i in range(1,len(c)-1)),reverse=True)[:5]
print("most uneven (ratio, picture, change):",[(round(float(x),2),n,round(float(y),2)) for x,n,y in u])
