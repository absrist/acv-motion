"""w9.py first[-last] ... : lines of version 9 with their time in the film and the times of their words (old reading), as seconds after the line's start"""
import os,sys,json,re
A=sys.argv[1:]; sys.path.insert(0,os.getcwd()); sys.argv=["x","none"]
import film_v9 as F
W=json.load(open(F.SCR+"v7/voice/raw_v7.wav.words.json",encoding="utf8"))
for a in A:
    p=a.split("-"); 
    for i in range(int(p[0]),int(p[-1])+1):
        if i not in F.where(): print(i,"CUT"); continue
        k,s,e=F.where()[i]; t=F.B.start(k)+s; l=F.LINES[i]; x=F.NEW.get(i)
        print(f"{i} {k} {int(t//60)}:{t%60:04.1f} ({e-s:.1f} s, line {l['b']-l['a']:.1f}) {'NEW ' if x else ''}{x or F.B.clean(l['text'])}")
        if not x: print("     "+" ".join(f"{w[2].strip()}@{w[0]-l['a']:.1f}" for w in W if l["a"]-.05<=w[0]<l["b"]))
