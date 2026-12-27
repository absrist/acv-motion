import re,datetime
now=datetime.datetime.now()
B="S:/ACViO/Veerappan - The Man The Forest Hid/00 Film Bible/"
def rw(p,f):
    s=open(p,encoding="utf8",newline="").read(); t=f(s); assert t!=s; open(p,"w",encoding="utf8",newline="").write(t)
def dl(s):
    nl="\r\n" if "\r\n" in s else "\n"; k="| 16:09 (PC) | **Go on with the next visuals"; assert s.count(k)==1
    return s.replace(k,"| 16:50 (PC) | **All 26 numbered stills are approved, full renders start on both machines** (Chapter IV: 1 to 4, 23, 24; Chapter V: 5 to 15, 25, 26; the desk for VI, VIII, XII: 16 to 22). Numbers 6, 9, 10, 13 become 4K stills with a slow push. Claude's change after the yes: in number 7 a dark man holds the far lantern and walks off with it; alone it hung in the air | \"Yes, render all\" |"+nl+k)
rw(B+"Decision Log.md",dl)
def sl(s):
    k="S09 differs from its list:"; assert s.count(k)==1
    return s.replace(k,"**All 26 approved by the user, 26 Dec 16:50 (\"Yes, render all\").** S08 v2: 1 dark man (from behind, far off) holds the lantern, stands still to frame 205, then walks off behind a trunk; v1 had a lantern hanging in the air.\n\n".replace("\n","\r\n" if "\r\n" in s else "\n")+k)
rw(B+"Shot List.md",sl)
def cw(s):
    old=re.search(r"_Last updated: ([^;_]*)",s).group(1).strip(); s=re.sub(r"_Last updated: [^_]*_",f"_Last updated: {now:%Y-%m-%d %H:%M} (PC); prev {old}_",s,count=1)
    k="Waiting for their yes; then full renders on both machines."; assert s.count(k)==1
    return s.replace(k,"**16:50: the user said yes to all 26. Full renders run on both machines** (Mac: its 7; PC: the desk, Gopinatham, the farm, the stream, the camp). 4K stills for 6, 9, 10, 13. No shutdown.")
rw("C:/Users/ACV/claude-memory/current-work.md",cw); print("ok",now)
