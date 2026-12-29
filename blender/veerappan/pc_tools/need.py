# what would be lost for good? per group: size, folders; for every picture folder that goes: is there a master on S: + second copy, and is the scene file still kept?
import collections, os, re, glob
L = [l.rstrip("\n").split("\t") for l in open("can_go.tsv", encoding="utf8") if l.count("\t") >= 2]; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; F = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/"
go = {p.replace("\\", "/").lower() for g, p, s in L}; G = collections.defaultdict(lambda: [0, 0]); D = collections.defaultdict(lambda: [0, 0, ""])
for g, p, s in L:
    G[g][0] += 1; G[g][1] += int(s); d = os.path.dirname(p.replace("\\", "/")); D[d][0] += 1; D[d][1] += int(s); D[d][2] = g
print({g: (n, round(b / 1e9, 1)) for g, (n, b) in sorted(G.items())})
ms = {os.path.basename(p)[:-4].lower(): p for p in glob.glob(F + "Masters 10-bit/**/*.mov", recursive=True)}; m2 = {os.path.basename(p)[:-4].lower() for p in glob.glob(V + "renders/masters second copy/**/*.mov", recursive=True)}
bl = [p.replace("\\", "/") for r in (V + "renders/", V + "renders/final/", V + "renders/final/stills/", F + "Blender/Queue VI to the Ending/scenes/") for p in glob.glob(r + "*.blend")]; keep = {os.path.basename(p)[:-6].lower() for p in bl if p.lower() not in go}
no = []; ns = []; big = 0
for d, (n, b, g) in D.items():
    if g[0] not in "13": continue
    k = re.sub(r"_(frames|raw)(_.*)?$", "", os.path.basename(d)).lower(); big += 1
    if k not in ms or k not in m2: no.append((os.path.basename(d), n, round(b / 1e9, 2)))
    if k not in keep: ns.append(os.path.basename(d))
print("masters on S:", len(ms), "second copies:", len(m2), "| picture folders of group 1:", big); print("no master of that exact name:", no); print("no kept scene file of that exact name on the PC or S::", ns)
print("files outside C:/Users/ACV:", sum(not p.replace("\\", "/").lower().startswith("c:/users/acv/") for g, p, s in L), "| kinds:", collections.Counter(os.path.splitext(p)[1].lower() for g, p, s in L).most_common(10))
print("master without a second copy:", sorted(set(ms) - m2)); C = collections.Counter(); 
for g, p, s in L:
    if p.lower().endswith((".blend", ".blend1")): C[g[:1] + " " + os.path.splitext(p)[1]] += 1
print("scene files on the list by group:", dict(C)); print("inside the film's folder or claude-memory:", sum("claude-memory" in p.lower() or "raw takes" in p.lower() or ".prproj" in p.lower() or ".wav" in p.lower() for g, p, s in L)); print([p for g, p, s in L if p.lower().endswith((".wav", ".prproj", ".flp"))][:5])
