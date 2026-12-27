import re, os, sys, difflib
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"); import importlib; V5 = importlib.import_module(os.environ.get("MOD", "silent_test_v6"))
T3, B = V5.T3, V5.B; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
t = open(sys.argv[1], encoding="utf-8").read(); parts = re.split(r"^## ", t, flags=re.M); KEY = {"IV,": "IV", "V,": "V", "VI,": "VI", "VII,": "VII", "VIII,": "VIII", "IX,": "IX", "X,": "X", "XI,": "XI", "XII,": "XII", "The": "End"}
for p in parts:
    head = p.split("\n")[0]; k = KEY.get(head.split(" ")[0])
    if not k or (k == "End" and "Ending" not in head): continue
    tl = [(x[0], x[2]) for x in B.timed(k) if x[2]]
    for line in p.split("\n"):
        if not line.startswith("|") or line.startswith("|---") or "What happens" in line: continue
        c = [x.strip().strip("*") for x in line.strip("|").split("|")]; m = re.match(r"(\d+):(\d+)(?: to (\d+):(\d+))?", c[0])
        a = int(m[1]) * 60 + int(m[2]) if m else None; b = int(m[3]) * 60 + int(m[4]) if m and m[3] else None
        q = re.findall(r'"([^"]+)"', " ".join(c[1:]))
        for s in q:
            best = max(((x, l, difflib.SequenceMatcher(None, s.lower().strip(". "), l.lower()).find_longest_match().size / max(4, len(s.strip(". ")))) for x, l in tl), key=lambda z: z[2]) if tl else None
            print(f"{k:4} {c[0]:16} \"{s[:46]}\" -> {mm(best[0])} {best[2]:.2f} {'' if a is not None and a - 3 <= best[0] <= (b or a) + 3 else '   <<<'}  | {best[1][:70]}")
