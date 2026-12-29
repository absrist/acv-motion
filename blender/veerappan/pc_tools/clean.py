# the cleaner: deletes ONLY files of can_go.tsv, one by one, each checked right before. clean.py dry|go [groups, e.g. 1,2,4]   (go only after the user's own yes in this chat)
# a file is left alone when: it isn't below an allowed folder, its size changed, it was written after the list, it belongs to an open scene, or (groups 1 and 3) its master or the master's second copy is missing or not whole
import os, sys, re, json, time, collections
D = os.path.dirname(os.path.abspath(__file__)); go = sys.argv[1] == "go"; want = set((sys.argv[2] if len(sys.argv) > 2 else "1,2,3,4,5,6,7").split(",")); LIST = D + "/can_go.tsv"; t0 = os.path.getmtime(LIST)
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; M = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/"; V = M + "blender/veerappan/"; R = V + "renders/"; ROOTS = (S, V, M + "hf-veerappan/"); COPY = R + "masters second copy/"; MAS = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Masters 10-bit/"
Q = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/claims/"; OPEN = {e["name"] for e in json.load(open(V + "render_queue_27dec.json", encoding="utf8")) if not os.path.exists(Q + e["name"] + "/done.txt") and not os.path.exists(Q + e["name"] + "/skip.txt")}
read = {os.path.basename(p)[:-4]: (p, n) for p, n, k, bad in json.load(open(D + "/masters_read.json")) if n == k and not bad}
ALIAS = {"CH07_S02_day-108_walk_v2": "CH07_S02_day-108_walk_v3", "INTRO_S07_road_v2": "INTRO_S07_papparapatti_ambulance_road_v2"}      # folder name -> name of its master, where they differ
def master_ok(folder):
    b = re.sub(r"_(frames|graded|post16).*$", "", folder.split("/")[0]); b = ALIAS.get(b, b)
    if b not in read: return False
    a = read[b][0].replace("\\", "/"); c = COPY + a[len(MAS):]; return os.path.exists(a) and os.path.exists(c) and os.path.getsize(a) == os.path.getsize(c)
OKM = {}; left = collections.Counter(); T = collections.defaultdict(lambda: [0, 0]); dirs = set(); log = open(D + "/deleted_%s.txt" % time.strftime("%d-%b_%H%M"), "a", encoding="utf8") if go else None
for l in open(LIST, encoding="utf8"):
    g, p, z = l.rstrip("\n").split("\t"); z = int(z)
    if g[0] not in want: continue
    if not p.startswith(ROOTS) or ".." in p: left["not below my folders"] += 1; continue
    try: st = os.lstat(p)
    except OSError: left["already gone"] += 1; continue
    if st.st_size != z or st.st_mtime > t0: left["changed since the list"] += 1; continue
    if p.startswith(R):
        q = p[len(R):]; f = q[len("from_mac/"):] if q.startswith("from_mac/") else q; top = f.split("/")[0]
        if g[0] in "13":
            if top not in OKM: OKM[top] = master_ok(f)
            if not OKM[top]: left["no whole master + second copy: " + top] += 1; continue
        if re.sub(r"_frames.*$", "", top) in OPEN or (q.startswith("final/") and q.count("/") == 1 and os.path.basename(q).split(".blend")[0] in OPEN): left["open scene"] += 1; continue
    if go:
        try: os.remove(p)
        except OSError as e: left["could not be removed: " + str(e)[:60]] += 1; continue
        log.write(p + "\n")
    T[g][0] += z; T[g][1] += 1; dirs.add(os.path.dirname(p))
if go:      # folders that are empty now
    n = 0
    for d in sorted(dirs, key=lambda d: -d.count("/")):
        while d.startswith(ROOTS) and d + "/" not in ROOTS:
            try: os.rmdir(d); n += 1; d = os.path.dirname(d)
            except OSError: break
    print("empty folders removed:", n)
for g, (z, n) in sorted(T.items()): print(f"{'removed' if go else 'would go'} {z / 1e9:7.2f} GB {n:6d} files  {g}")
print(f"{'REMOVED' if go else 'WOULD GO'} {sum(t[0] for t in T.values()) / 1e9:.2f} GB, {sum(t[1] for t in T.values())} files | left alone: {dict(left)}")
