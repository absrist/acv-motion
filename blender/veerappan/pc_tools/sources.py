# every path on C: that ANY version of the rough film, the Premiere timeline or a check script can read -> sources.json
import sys, os, re, json, glob; sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); sys.argv = ["x", "none"]
import silent_test_v9 as V9, silent_test_v7 as V7, even_v1 as EV
T3, N, B = V9.T3, V9.N, V9.B; P = set()
def add(x):
    if isinstance(x, (list, tuple)): [add(y) for y in x]
    elif isinstance(x, dict): [add(y) for y in x.values()]
    elif isinstance(x, str):
        x = re.sub(r"^\d:(?=[A-Za-z]:)", "", x).replace("\\", "/")
        if re.match(r"[Cc]:/", x): P.add(x)
for m in list(sys.modules.values()):
    f = getattr(m, "__file__", None) or ""
    if "silent_test" in f.replace("\\", "/"):
        for k, v in list(vars(m).items()):
            if k.isupper() or k in ("MOV", "STILL", "OVER", "NEWF", "OLDF", "NEWPV", "FIN", "MAP", "SPLIT", "NEW6"): add(v)
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan"
for f in glob.glob(V + "/silent_test/**/*.py", recursive=True) + glob.glob(V + "/silent_test/**/*.json", recursive=True) + glob.glob(V + "/pc_tools/*.*") + glob.glob(V + "/chapter*/*.py") + glob.glob(V + "/figures/*.py") + glob.glob(V + "/*.py") + glob.glob(V + "/*.sh"):
    if os.path.getsize(f) > 3e6: continue
    for m in re.finditer(r"(?:[Cc]:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad|\$S|\{S\})/([\w\-./#]+)", open(f, encoding="utf8", errors="ignore").read()): P.add(S + "/" + m.group(1).rstrip("./"))
P = sorted(p for p in P if os.path.exists(p) and p.rstrip("/") not in (S, V, V + "/renders") and len(p) > len("C:/Users/ACV/"))
json.dump(P, open(os.path.dirname(os.path.abspath(__file__)) + "/sources.json", "w"), indent=0); print(len(P), "paths;", "folders right below the scratch folder:", [p[len(S) + 1:] for p in P if p.startswith(S) and p.count("/") == S.count("/") + 1 and os.path.isdir(p)]); print("others, not in scratch:", [p[-90:] for p in P if not p.startswith(S)][:60])
