# addq.py NAME FRAMES W WHO FIRST [NOISE] ... : puts scenes on the big list (6 values each)
import json, sys
p = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\motion\blender\veerappan\render_queue_27dec.json"; raw = open(p, encoding="utf8").read(); L = json.loads(raw); a = sys.argv[1:]
for i in range(0, len(a), 6):
    n, f, w, who, first, noise = a[i:i + 6]; e = dict(name=n, frames=int(f), w=float(w), who=who, folder=n.split("_")[0] + " v1", first=int(first)); e.update({} if noise == "-" else {"noise": noise}); L = [x for x in L if x["name"] != n] + [e]; print(e)
ind = 0; open(p, "w", encoding="utf8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=ind)); print(len(L), "scenes")
