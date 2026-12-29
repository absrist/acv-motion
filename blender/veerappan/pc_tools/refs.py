# which scratch folders are named in scripts: 1) scripts of V (the real tools), 2) scripts of the scratchpad that the loop and the checks use
import os, re, collections
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad"; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan"
top = {e.name for e in os.scandir(S) if e.is_dir()}; R = collections.defaultdict(lambda: collections.defaultdict(set))
def scan(root, tag, skip=()):
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in ("renders", "node_modules", ".git", "__pycache__") and x not in skip]
        for f in fs:
            if not f.endswith((".py", ".sh", ".mjs", ".txt", ".json")) or os.path.getsize(os.path.join(d, f)) > 3e6: continue
            try: t = open(os.path.join(d, f), encoding="utf8", errors="ignore").read()
            except OSError: continue
            for m in re.finditer(r"(?:730003595288[/\\]+scratchpad[/\\]+|\$S/|\bS \+ [\"'f]+|\{S\}/|\$SS/)([A-Za-z0-9_]+)(?:[/\\]+([A-Za-z0-9_\-\.]+))?", t):
                if m.group(1) in top: R[m.group(1)][tag].add((f, m.group(2) or ""))
scan(V, "V")
for x in ("pv", "st", "night", "v7", "v8", "v6", "v5", "eye", "ppro"):
    if os.path.isdir(S + "/" + x): scan(S + "/" + x, "S:" + x)
for k in sorted(R, key=lambda k: k.lower()):
    a = R[k]["V"]; print(f"{k:10s} V: {len({f for f, _ in a}):3d} files  subs " + ", ".join(f"{s or '.'}({n})" for s, n in collections.Counter(s for _, s in a).most_common(14)))
