# every path of the temp folder that ANY script of the Veerappan tools, the graphics projects or the kits names -> sources_wide.json; and which of them stand on the go list now (plain text search, no heavy patterns)
import os, re, json, collections
M = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools"; S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; P = collections.defaultdict(set); KEY = "730003595288"; nf = 0
TAIL = re.compile(r"[/\\]+([\w\-][\w\-./#]*)")
for r in (M + "/motion/blender/veerappan", M + "/motion/hf-veerappan", M + "/motion/_kit", M + "/scripts", M + "/motion/acv-remotion/src"):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ("renders", "node_modules", "__pycache__", "assets", ".git", "out", "plates", "plates_v2", "previews")]
        for f in fs:
            q = d + "/" + f
            if not f.endswith((".py", ".sh", ".mjs", ".js", ".ts", ".tsx", ".html", ".txt", ".md")) or os.path.getsize(q) > 1.5e6: continue
            t = open(q, encoding="utf8", errors="ignore").read()
            if KEY not in t: continue
            nf += 1; V = {"S"}; w = os.path.relpath(q, M + "/motion").replace("\\", "/")
            for ln in t.splitlines():
                if KEY in ln:
                    i = ln.find(KEY); h = ln[max(0, i - 160):i]; m = re.search(r"(\w+)\s*=\s*r?[\"']?[A-Za-z]:[^=]*$", h); 
                    if m: V.add(m.group(1))
                    for part in ln.split(KEY)[1:]:
                        part = part.replace("\\", "/")
                        if part.startswith(("/scratchpad", "//scratchpad")): 
                            m = TAIL.match(part.split("scratchpad", 1)[1]); 
                            if m: P[m.group(1).rstrip("./")].add(w)
            for x in V:
                for pre in ("$" + x + "/", "${" + x + "}/", "{" + x + "}/", x + ' + "/', x + " + '/", x + ' + f"/', x + ' + "', "$" + x + "\\"):
                    i = t.find(pre)
                    while i >= 0:
                        m = re.match(r"[\w\-][\w\-./#]*", t[i + len(pre):i + len(pre) + 200].replace("\\", "/"))
                        if m: P[m.group(0).rstrip("./")].add(w)
                        i = t.find(pre, i + len(pre))
G = [l.rstrip("\n").split("\t") for l in open(S + "/space/can_go.tsv", encoding="utf8")]; G = [(p[len(S) + 1:], int(z)) for g, p, z in G if p.startswith(S)]; W = {}; by = collections.defaultdict(lambda: [0, 0])
for p, z in G:
    q = p
    while q: by[q][0] += z; by[q][1] += 1; q = q.rpartition("/")[0]
for q in sorted(P):
    if not q or not os.path.exists(S + "/" + q): continue
    W[q] = sorted(P[q])
    if q in by: print(f"{by[q][0] / 1e9:6.2f} GB {by[q][1]:6d} files on the go list: '{q}' named in {sorted(P[q])[:3]}{' +' + str(len(P[q]) - 3) if len(P[q]) > 3 else ''}")
json.dump(W, open(S + "/space/sources_wide.json", "w"), indent=0); print("scripts read", nf, "| paths named and there:", len(W))
