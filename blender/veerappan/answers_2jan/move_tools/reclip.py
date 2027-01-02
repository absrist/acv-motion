"""reclip.py SHORT=FRAMES ... : the preview clip again, every picture at its own place (the newest picture that isn't after this moment); exactly as long as the final"""
import sys,os,re,cv2,subprocess
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; FF="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
for a in sys.argv[1:]:
    n,L=a.split("="); L=int(L); d=S+"mv/p/"+n+"/"; P=sorted((int(re.search(r"(\d+)\.png$",f)[1]),f) for f in os.listdir(d) if re.match(r"f_\d+\.png$",f)); I={}; o=S+f"mv/{n}.mp4"
    im=cv2.imread(d+P[0][1]); h,w=im.shape[:2]; size={}
    pr=subprocess.Popen([FF,"-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","24","-i","-","-vf","scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709","-c:v","libx264","-crf","16","-preset","veryfast",o+".tmp.mp4"],stdin=subprocess.PIPE); last=-1
    for f in range(1,L+1):
        k=max([i for i,(q,_) in enumerate(P) if q<=f] or [0])
        if k!=last: im=cv2.imread(d+P[k][1]); im=im if im.shape[:2]==(h,w) else cv2.resize(im,(w,h)); last=k
        pr.stdin.write(im.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.replace(o+".tmp.mp4",o); g=[b[0]-c[0] for c,b in zip(P,P[1:])]; print(n,L,"from",len(P),"pictures, steps",sorted(set(g)))
