# how far the whole picture moves, in px per picture at 1920 (finds camera tugs): uv run --offline -q --with numpy python -I shift.py FILE FROM TO
import sys, subprocess, numpy as np
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); W,H=960,540
r=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"select='between(n,{a-1},{b-1})',scale={W}:{H},format=gray","-fps_mode","passthrough","-pix_fmt","gray","-f","rawvideo","-"],stdout=subprocess.PIPE).stdout
v=np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.float32); w=np.outer(np.hanning(H),np.hanning(W)); F=[np.fft.rfft2((p-p.mean())*w) for p in v]; o=[]
def sub(c,i,n):
    l,m,h=c[(i-1)%n],c[i],c[(i+1)%n]; d=l-2*m+h; return i+(0 if d==0 else .5*(l-h)/d)
for i in range(1,len(F)):
    x=F[i]*np.conj(F[i-1]); x/=np.abs(x)+1e-6; c=np.fft.irfft2(x,(H,W)); y0,x0=np.unravel_index(c.argmax(),c.shape); y=sub(c[:,x0],y0,H); z=sub(c[y0],x0,W); y-=H*(y>H/2); z-=W*(z>W/2); o.append(f"{a+i}:{z*2:+.1f}/{y*2:+.1f}")
print("  ".join(o))
