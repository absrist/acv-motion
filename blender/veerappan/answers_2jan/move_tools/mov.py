import os,sys
A=sys.argv[1:]; sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
for c in A: print(c, F.N.MOV.get(c) or F.X.STILL.get(c))
for k in F.B.ORDER:
    for z in F.segs(k):
        if any(c in z[2] for c in A): print(k, "%.1f"%(F.B.start(k)+z[0]), "%.1f"%(z[1]-z[0]), z[2])
