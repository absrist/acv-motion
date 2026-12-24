import re,sys
sys.stdout.reconfigure(encoding="utf8")
D="S:/ACViO/Veerappan - The Man The Forest Hid/02 Script/Drafts/Veerappan_"
F={"Open":"cold_open_script_v2","Assume":"lets_assume_v4","I":"chapter_I_The_Cassette_script_v2","II":"chapter_II_The_Hut_script_v5","III":"chapter_III_The_Jail_script_v4","IV":"chapter_IV_The_Petition_script_v3","V":"chapter_V_The_New_Moon_script_v3","VI":"chapter_VI_The_Moustache_script_v2","VII":"chapter_VII_The_Medallion_script_v4","VIII":"chapter_VIII_The_Verdict_script_v3","IX":"chapter_IX_The_Minister_script_v2","X":"chapter_X_The_Northern_Star_script_v3","XI":"chapter_XI_The_Cataract_script_v3","XII":"chapter_XII_The_Ambulance_script_v4","End":"ending_The_Grave_script_v2"}
def lines(k):
    t=open(D+F[k]+".md",encoding="utf8").read().replace("\r","")
    if k=="Assume": t="## A\n"+t[t.index("Let's assume the story"):t.index("## Notes")]
    else:
        m=re.search(r"\n## (A |Scene 1|I-01)",t); t=re.split(r"\n## (?:Your call|Left out|Notes|Sources|What comes|What changed|Care)",t[m.start():])[0]
    out=[];s=""
    for l in t.split("\n"):
        l=l.strip()
        if l.startswith("## "): s=l[3:].split("·")[0].strip(); continue
        if not l or l[0] in "|_>[" or l.startswith(("**","---")): continue
        out.append((s,l))
    return out
def words(l): return len(re.sub(r"\((?=[^)]*[A-Z]{2})[^)]*\)","",l).split())
mm=lambda s:f"{int(round(s))//60}:{int(round(s))%60:02d}"
# line starts that go; (new lines that join the gap)
CUT={
"Assume":(["And let's walk through it","Think about that for","15 minutes, and the farm","Either way, you're left","Who told him?","In the old house, dinner","3 of them stay back","Parvathamma looks up","Rajkumar tells everyone",'"Ayya, polaam."',"Somewhere south of it","About 12 with rifles","So that's one version","In *Frontline*","A lawyer for one","And the court? The","The High Court's ruling, 2026"],["And that ruling tells the first night 2 ways. Page 4."]),
"III":(["In 2007, the commission","3 August. The list","Karnataka's ministers talk","Could they use force","2 days later, it's","₹10,000 each","The second bus was","It takes the wounded","12 of the accused"],[]),
"IV":(["Go back 1 day","An opposition member told","12 relatives","At 3:50","At 4, the bail","The judge sits","An officer is on his way","At half past 5, he","The Chief Minister's answer","But yes, something","An hour and a half","The next day, it's","He goes to the court in Mysuru","The government has given in","The judge decided he had","The judges aren't moved","Later they write down","What happens to the witnesses","Karnataka answers","First the 5 men","On 20 September","By evening, she","In October, the judges","Give in to him today"],["And they have questions."]),
"V":(["On a tape from the forest","The police don't believe him","Govindaraj, who was there","Veerappan's wife would later","The other officers tell","A villager who's meant","In that village, the first","Not everybody believed","Why did he run","He'd wanted to see","He went to her","The family believes","Karnataka is shut","By one account, he'd just asked","And then 1 goes","The gang packs up"],["The police don't believe all of it."]),
"VI":(["A former police officer","The man he remembers","He couldn't believe","He wants the talks","It's on TV, days","Later, Veerappan boasts","Gopal doesn't help","Another time, he'd","And Rajkumar's family flies","And from Veerappan, there's","One series claims","What's on record","Govindaraj was asked","Nedumaran's about to","For being anti","Nedumaran has an answer","Then don't send","There was going to be","He's still in Chennai","He's gone in 5","And Nedumaran isn't"],[]),
"VII":(["He's had heart","People have come before","And every time, they left","And the first reports","We couldn't find anybody","Somebody who was there","And the message has","In 1 version, he's handed","In another, he's been free","And by midnight, they're"],["Every version has its own road."]),
"VIII":(["September. Tamil","Karnataka's Chief Minister answers","He's even got a list","There are names on it","1 series has","But the police chief stands","A forest official","And there's a farmer","They were planning a kidnapping","It happened within","In court, he admitted","The judges didn't believe","And where was he, all","But there are 3 clues","In September, 1 man","In October, another","And in November, in 1 version","So we think the camps","Why did it take a whole","Why did nobody bring","That's the ruling from the beginning"],["And Karnataka's Chief Minister? No money was paid, he said."]),
"IX":(["In 2001, his wife","Nobody answered, she","The BBC wrote","June 2002","He turns it down","An inquiry, a magazine","The BBC had it another","We couldn't find that","Nagappa's wife goes","The Deputy Prime","And Karnataka's police chief","Now he's in jail","Had anyone ever held","Once.","1986. Bengaluru","He's come to the city","You've met the officer","Srinivas. The man","They hold Veerappan","And then he's gone","How? He told a hostage","\"A good man","By his own account, this","After this, they were","5 years later, Srin","Since then, nobody had"],[]),
"X":(["Not for the first","They never stay more","They eat before","For a while, she said","Then there was a police raid","With his daughter, the police","By 1 report, the plan","In 1 series, it's","14 years later","Nobody had promised","So he starts with a debt","People in the villages had","By his account, some","He has them paid","He'd got out of a guest house"],["In 1986, the police had him in a guest house. He got out of that one too."]),
"XI":(["In court, the state said","And an old task force","How do you know he","By 1 report, he can't","And they'd offered him","Each time, it came","By 1 report, that's just","The forest's thinner"],[]),
"XII":([],[]),
"End":(["His wife blamed them","His wife took 3","Even the foresters","10 years later, 6","A promise has to"],[]),
}
if __name__=="__main__":
    ta=tb=0; show=[]; G=sys.argv[1:] 
    for k in F:
        L=lines(k); W=sum(words(l) for _,l in L); cut,new=CUT.get(k,([],[])); keep=[];gone=[]
        for c in cut:
            n=[l for _,l in L if l.startswith(c)]
            if len(n)!=1: print("!!",k,c,len(n))
        for s,l in L: (gone if any(l.startswith(c) for c in cut) else keep).append((s,l))
        N=sum(words(l) for _,l in keep)+sum(words(l) for l in new)
        a,b=W/92*60,N/92*60; ta+=a; tb+=b; print(f"{k:7}{mm(a):>6} -> {mm(b):>6}  -{mm(a-b)}   running {mm(ta):>6} {mm(tb):>6}")
        if k in G: print("  GONE: "+" / ".join(f"{l} <{round(words(l)/92*60)}s>" for _,l in gone))
        if k in show: print("  KEEP: "+" / ".join(f"[{s}] {l}" if i==0 or keep[i-1][0]!=s else l for i,(s,l) in enumerate(keep)))
