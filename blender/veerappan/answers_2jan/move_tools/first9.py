import os,sys
sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
for k in F.B.ORDER:
    s=F.B.start(k); print("==",k,"%d:%04.1f"%(s//60,s%60)); 
    for z in F.segs(k):
        if z[0]<12: print("   pic +%.1f to +%.1f"%(z[0],z[1]),z[2][:50])
    for e,a in zip(F.table(k),F.V9.news(k)):
        if a<12 and e[5]>0: print("   +%.1f"%a,e[4],(e[2] or "(pause %.1f)"%e[5])[:90])
