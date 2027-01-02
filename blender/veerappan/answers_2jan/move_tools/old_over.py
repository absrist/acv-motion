import os,sys,json
sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
c=json.load(open(F.SCR+"cards/list/cards_v2.json",encoding="utf8")); by={}
for n,x in enumerate(c): by.setdefault(x["i"],[]).append(f'{n}{x["k"]}:{x["w"][:22]}')
f=lambda t:"%d:%04.1f"%(t//60,t%60); W=F.where()
for k in F.B.ORDER:
    s0=F.B.start(k); S=F.segs(k); R=[]
    for o,(l,off,dur,w) in zip(F.ov_old(k,S),F.N.OVER.get(k,[])): i=next((i for i,x in F.TXT[k] if (F.NEW.get(i) or x).startswith(l)),None); R.append((o.a,o.b,w,i))
    print("==",k)
    for a,b,w,i in sorted(R): near=[q for j in range((i or 0)-1,(i or 0)+2) for q in by.get(j,[])]; print(f"{f(s0+a)}-{f(s0+b)} {i} {w[:78]} | {near}")
