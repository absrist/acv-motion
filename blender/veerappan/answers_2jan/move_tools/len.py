import os,sys
sys.path.insert(0,os.getcwd()); sys.argv=[sys.argv[0]]+sys.argv[1:]; A=sys.argv[1:]; sys.argv=["x","none"]
import film_v9 as F
for c in A:
    try: F.T3.make(c); print(c,"%.1f s"%F.T3.length(c),[os.path.basename(f) for f in F.N.MOV[c]])
    except Exception as e: print(c,repr(e)[:100])
