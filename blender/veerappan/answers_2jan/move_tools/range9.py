"""range9.py first-last ... : pictures and lines of version 9 side by side"""
import os,sys
A=sys.argv[1:]; sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
f=lambda t:"%d:%04.1f"%(t//60,t%60)
for a in A:
    p=[int(x) for x in a.split("-")]; W=F.where(); L=[i for i in range(p[0],p[-1]+1) if i in W]; k=W[L[0]][0]; s0=F.B.start(k); a0,a1=W[L[0]][1],W[L[-1]][2]
    R=[(z[0],0,"PIC "+z[2][:60]+" (%.1f s)"%(z[1]-z[0])) for z in F.segs(k) if z[1]>a0 and z[0]<a1]+[(W[i][1],1,"   %d %s%s"%(i,"NEW " if i in F.NEW else "",F.NEW.get(i) or F.B.clean(F.LINES[i]["text"]))) for i in L]+[(o[1],2,"      over: "+str(o[3])+" from %s"%o[0][:30]) for o in []]
    for t,_,x in sorted(R): print(f(s0+t),x)
