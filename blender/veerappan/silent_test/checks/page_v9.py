"""page_v9.py OUT.html VIDEO.mp4 KEY "TITLE" "HINT html" : the watch page for version 9. New since version 8: lines without a voice stand in gold below the picture (drawn by the page), times and chapters come from film_v9.py. Run from inside silent_test with -I."""
import sys, os, re, json
A = sys.argv[1:]; sys.path.insert(0, os.getcwd()); sys.argv = ["x", "none"]
import film_v9 as F
B = F.B; src = F.__file__ and "S:/ACViO/Veerappan - The Man The Forest Hid/10 Exports/Review Drafts/Veerappan_V8_at-your-pace_v3 - WATCH HERE.html"; s = open(src, encoding="utf8").read()
P = [[round(B.start(k), 1), " ".join(x for x in B.NAME[k] if x) or k] for k in B.ORDER]; P[0][1], P[-1][1] = "COLD OPEN", "THE GRAVE"; S = [[round(B.start(k) + z[0], 1), re.split(r"[@~^=!]", z[2].split(":", 1)[-1])[0]] for k in B.ORDER for z in F.segs(k)]; END = B.start("End") + B.timed("End")[-1][1]
G = []
for k in B.ORDER:
    for e, a in zip(F.table(k), F.V9.news(k)):
        i = e[4]
        if i in F.NEW and i not in F.VOICE and e[5] > 0: t = B.start(k) + a; G.append([round(t, 2), round(t + e[5] + .25, 2), F.NEW[i]])
G.sort(); [g.__setitem__(1, min(g[1], h[0] - .04)) for g, h in zip(G, G[1:])]
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{A[3]}</title>", s, count=1); rep("Veerappan_V8_at-your-pace_v3.mp4", A[1]); rep("K='veer_v8_voice_v3'", f"K='{A[2]}'"); rep('max="3781"', f'max="{int(END)}"')
s, n = re.subn(r"const P=\[\[.*?\]\];\n", lambda m: "const P=" + json.dumps(P) + ";\n", s, count=1, flags=re.S); assert n == 1
s, n = re.subn(r"const S=\[\[.*?\]\];\n", lambda m: "const S=" + json.dumps(S) + ";\nconst G=" + json.dumps(G, ensure_ascii=False) + ";\n", s, count=1, flags=re.S); assert n == 1
a = s.index("<b>This is the film at your own pace"); b = s.index("Click here or press Space to start."); s = s[:a] + A[4] + "<br><br>" + s[b:]
rep("</style>", "#gold{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:center;text-align:center;padding:0 24px;color:#ffc27a;font-weight:600;line-height:1.25;opacity:0;transition:opacity .18s;pointer-events:none;text-wrap:balance}\n#gold.on{opacity:1}\n</style>")
rep('<div id="toast" role="status"></div>', '<div id="gold" lang="en"></div><div id="toast" role="status"></div>')
rep("const w=wr.clientWidth,h=wr.clientHeight,k=Math.min(w/1040,h/585);", "const w=wr.clientWidth,H=wr.clientHeight,z=Math.max(64,Math.round(H*.1)),h=H-z,k=Math.min(w/1040,h/585);gd.style.height=z+'px';gd.style.fontSize=Math.max(17,Math.min(34,Math.round(H*.036)))+'px';gd.style.display='';")
rep("}else{v.style.cssText='';v.controls=true}", "}else{gd.style.display='none';v.style.cssText='';v.controls=true}")
rep("const wr=document.getElementById('wrap'),", "const gd=document.getElementById('gold'),wr=document.getElementById('wrap'),")
rep("const TT=document.title;", "let gl=-1;const gold=()=>{const t=v.currentTime;let i=G.findIndex(g=>g[0]<=t&&t<g[1]);if(i!==gl){gl=i;if(i>=0)gd.textContent=G[i][2];gd.classList.toggle('on',i>=0)}requestAnimationFrame(gold)};gold();\nconst TT=document.title;")
open(A[0], "w", encoding="utf8", newline="\n").write(s); print("page", A[0], "| gold lines", len(G), "| pictures", len(S), "| end", round(END, 1))
