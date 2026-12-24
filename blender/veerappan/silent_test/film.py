"""The 1:21 film as 1 list of items: (part, section, text or None, weight). Built from the newest scripts + the plan's cuts + small joins. For the silent test only: no script is changed."""
import re,sys,importlib.util
sys.stdout.reconfigure(encoding="utf8")
sp=importlib.util.spec_from_file_location("c","cuts4.py"); c=importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
def raw(k):
    t=open(c.D+c.F[k]+".md",encoding="utf8").read().replace("\r","")
    if k=="Assume": t="## A\n"+t[t.index("Let's assume the story"):t.index("## Notes")]
    else:
        m=re.search(r"\n## (A |Scene 1|I-01)",t); t=re.split(r"\n## (?:Your call|Left out|Notes|Sources|What comes|What changed|Care)",t[m.start():])[0]
    out=[];s=""
    for l in t.split("\n"):
        l=l.strip()
        if l.startswith("## "): s=l[3:].split("·")[0].strip(); continue
        if l.startswith("["): out.append([s,None,3.2 if "Long" in l else 1.6 if "Beat" in l else 3.2]); continue
        if not l or l[0] in "|_>" or l.startswith(("**","---")): continue
        l=re.sub(r"\s*\((?=[^)]*[A-Z]{2})[^)]*\)","",l).replace("*","")
        out.append([s,l,len(l.split())+.6])
    return out
P={k:raw(k) for k in c.F}
for k,(cut,_) in c.CUT.items():
    P[k]=[x for x in P[k] if x[1] is None or not any(x[1].startswith(re.sub(r"\*","",q)) for q in cut)]
T=lambda s,l:[s,l,len(l.split())+.6]
def ed(k,a,b):
    n=[i for i,x in enumerate(P[k]) if x[1] and x[1].startswith(a)]; assert len(n)==1,(k,a,len(n)); P[k][n[0]]=T(P[k][n[0]][0],b)
def ins(k,a,*b):           # before the line that starts with a
    n=[i for i,x in enumerate(P[k]) if x[1] and x[1].startswith(a)]; assert len(n)==1,(k,a,len(n)); s=P[k][n[0]][0]; P[k][n[0]:n[0]]=[T(s,l) for l in b]
def sub(k,a,x,y):
    n=[i for i,z in enumerate(P[k]) if z[1] and z[1].startswith(a)]; assert len(n)==1,(k,a,len(n)); z=P[k][n[0]]; assert x in z[1],(z[1],x); P[k][n[0]]=T(z[0],z[1].replace(x,y))
ins("I","Nobody's ever proved","So how did he know Rajkumar was here?")
ins("III","And in 2012","In 2007, the commission asked for money, for 89 victims.")
ed("IV","Because of 1 man","1 man stopped it, with a petition."); ins("IV","Veerappan isn't getting","And they have questions.")
ed("IV","But first, there","And then there's a night in September. Day 60. No moon.")
sub("V","And at 5","And at 5","At 5"); ins("V","But the police can also","The police don't believe all of it."); sub("V","But the police can also","the police","they"); sub("V","By that same","By that same","By one")
sub("V","But when Veerappan asked","But when","When"); sub("V","Rajkumar's youngest"," too",""); 
sub("VI","In December 1994","the police officer","a police officer"); sub("VI","So there's no deal","now he","now Nedumaran")
ed("VII","But the first 2","But 2 of them end in the same village. Muzhiyanur."); ed("VII","Veerappan had asked him for 1 thing","Veerappan had asked for 1 thing. Keep it quiet, for 3 days."); ins("VII","But 2 of them","Every version has its own road.")
sub("VIII","Rajkumar had asked"," that himself"," himself"); ins("VIII","So Tamil Nadu's anti","And Karnataka's Chief Minister? No money was paid, he said.")
ins("IX","And in the forest, he writes","Now he's in jail.")
sub("X","And he stops chasing","And he","So he"); ins("X","This time, he didn't","In 1986, the police had him in a guest house. He got out."); sub("X","But if she's right","she's","the young woman's")
k=next(i for i,x in enumerate(P["VI"]) if x[1] and x[1].startswith("He brings a message")); P["VI"][k+1:k+1]=[[P["VI"][k][0],None,1.6],T(P["VI"][k][0],"The governments did think about force. They decided it was too dangerous for the hostages.")]
ins("VIII","So here's our reading","No court ever found that.")
ed("VIII","There's 1 more page","And there's 1 last page."); ed("IX","Sunday, 25 August","Sunday, 25 August 2002."); ed("End","Every one of them has","Every retelling has its own hero.")
# Chapter VIII in its new order: the night again, who told him, the 18 years, the money, the 150 rupees, the list. The book's hook comes over from the end of VII
V7=P["VII"]; i=next(i for i,x in enumerate(V7) if x[1] and x[1].startswith("And 2 years later, the man")); hook=[x for x in V7[i:]]; P["VII"]=V7[:i]
S={}
for x in P["VIII"]: S.setdefault(x[0],[]).append(x)
A=P["Assume"]; j=next(i for i,x in enumerate(A) if x[1] and x[1].startswith("The men from the road talk")); night,court=A[:j],A[j:]
while night and night[-1][1] is None: night.pop()
D=S["D"]; q=next(i for i,x in enumerate(D) if x[1] and x[1].startswith("Who told him Rajkumar")); F=S["F"]; r=next(i for i,x in enumerate(F) if x[1] and x[1].startswith("The state appeals"))
for x in hook: x[0]="A"
hook[0]=T("A","And 2 years after he came home, the man who was Karnataka's police chief that year writes a book.")
F2=[x for x in F[r+1:]]; tail=next(i for i,x in enumerate(F2) if x[1] and x[1].startswith("1 of those men had"))
P["VIII"]=[T("N","He's home. But there's still the question from the first night.")]+[["N",*x[1:]] for x in D[q:q+1]]+[["N",None,1.6]]+[["N",*x[1:]] for x in night]+[["N",None,3.2]]+D[q+1:]+F[:r+1]+[T("F","And that ruling tells the first night 2 ways. Page 4.")]+[["F",*x[1:]] for x in court]+[F2[tail],["F",None,3.2]]+hook+S["A"]+S["B"]+S["C"]+[x for x in F2[tail+1:]]+S["G"]
del P["Assume"]
# the quiet shot of the camp in III, between the jail and the answer: 5 s, no words
k=next(i for i,x in enumerate(P["III"]) if x[1] and x[1].startswith("6 August. Day 8")); P["III"][k:k]=[["Q",None,7.7]]
def tidy(L):               # 2 pauses in a row become 1; no pause first
    o=[]
    for x in L:
        if x[1] is None and o and o[-1][1] is None and x[0]==o[-1][0] and x[0]!="Q": o[-1]=[x[0],None,max(x[2],o[-1][2])]; continue
        o.append(list(x))
    return o
P={k:tidy(v) for k,v in P.items()}
SPW=60/92
def length(k): return 384.0 if k=="I" else sum(len(x[1].split()) for x in P[k] if x[1])*SPW+(5 if k=="III" else 0)
if __name__=="__main__":
    t=0
    for k in P:
        if k in sys.argv[1:]:
            s=None
            for i,x in enumerate(P[k]):
                if x[0]!=s: s=x[0]; print(f"\n[{k} {s}] ",end="")
                print(f"{i}:{x[1] if x[1] else '~~' if x[2]>2 else '~'}",end=" | ")
            print()
    for k in P: print(k,c.mm(t),"+",c.mm(length(k))); t+=length(k)
    print("end",c.mm(t))
