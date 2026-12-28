# motion_sheets.py OUTFOLDER    (29 Dec) 9 moments of movement of every waiting scene on the render list, 1 sheet each (name on top): for eyes that only look for things that break while something moves (a hole in a body, a foot in the air, a thing that floats or cuts through another)
import os, sys, json, glob, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
F = "S:/ACViO/Veerappan - The Man The Forest Hid/"; V = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/"; out = sys.argv[1]; os.makedirs(out, exist_ok=True); L = json.load(open(V + "render_queue_27dec.json", encoding="utf8")); CL = F + "05 Videos/Blender/Queue VI to the Ending/claims/"; FI = F + "05 Videos/Graphics/"
def state(e): d = CL + e["name"]; n = os.listdir(d) if os.path.isdir(d) else []; return "done" if any("done" in x for x in n) else "skip" if any("skip" in x for x in n) else "open"
def rank(p): m = re.search(r"_v(\d+)\.mp4$", p); return int(m[1]) if m else 0
def one(e):
    n = e["name"]; b = re.sub(r"_v\d+$", "", n)
    c = sorted(glob.glob(F + f"03 Storyboard/Review sheets/{b}*move_preview*.mp4"), key=lambda p: (os.path.getmtime(p), rank(p))) or [f"{F}05 Videos/Placeholders/Scenes still rendering/{e['folder']}/{n}.mp4"]
    v = cv2.VideoCapture(c[-1]); N = int(v.get(7)); R = []
    if N < 5: return n, "no preview"
    for i in range(9):
        v.set(1, int(N * (.03 + .94 * i / 8))); ok, f = v.read()
        if not ok: f = np.zeros((360, 640, 3), np.uint8)
        f = cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA).copy(); cv2.putText(f, "%.1f s" % (N * (.03 + .94 * i / 8) / 24), (8, 24), 0, .65, (0, 0, 0), 4); cv2.putText(f, "%.1f s" % (N * (.03 + .94 * i / 8) / 24), (8, 24), 0, .65, (255, 255, 255), 2); R.append(f)
    im = np.vstack([np.hstack(R[i:i + 3]) for i in (0, 3, 6)]); t = np.zeros((40, 1920, 3), np.uint8); cv2.putText(t, n + "   (" + os.path.basename(c[-1]) + ")", (8, 28), 0, .8, (255, 255, 255), 2); cv2.imencode(".jpg", np.vstack([t, im]), [1, 90])[1].tofile(f"{out}/{n}.jpg"); return n, os.path.basename(c[-1])
W = [e for e in L if state(e) == "open"]; r = list(ThreadPoolExecutor(6).map(one, W)); print(len(W), "waiting scenes"); [print("  ", a, "|", b) for a, b in r if b == "no preview" or re.search(r"_v(\d+)$", a)[1] not in b]
