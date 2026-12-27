"""Version 6 of the silent test (PC, 28 Dec 2026, night): version 5 with the 5 scenes that were repaired after it: the march and the bus stop (real legs under long cloth), her voice (the hut's post is wood),
the night path and the last light (the shirt's hem, whole feet). Same words, same length. Nothing here is a full render.
  python silent_test_v6.py clips | sheets VI VII IX | parts | join <out.mp4> | page <out.html> <name of the mp4 next to it>
Other small films: `import silent_test_v6` first, then their own script: they get these clips."""
import os, sys, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v5 as V5
from concurrent.futures import ThreadPoolExecutor
T3, B, N, S = V5.T3, V5.B, V5.N, V5.S; O6 = S + "v6/"; CL6 = O6 + "clips/"
for d in (CL6, O6 + "parts", O6 + "sheets"): os.makedirs(d, exist_ok=True)
NEW6 = {k: O6 + k for k in ("march", "bstop", "voice", "ygroup", "yout")}; wc5 = T3.wc
T3.wc = lambda n: CL6 + n + ".mp4" if n in NEW6 else wc5(n)
V5.NEWF.update(NEW6); [V5.OLDF.pop(k, None) for k in NEW6]; N.MOV.update({k: ["2:" + d] for k, d in NEW6.items()})
B.PARTS, B.SHEETS = O6 + "parts", O6 + "sheets"; CHANGED = ["VI", "VII", "IX"]
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "clips":
        for k in sys.argv[2:] or NEW6: print(V5.clip(k), flush=True)
    elif c == "part": T3.render(sys.argv[2])
    elif c == "parts":
        for k in B.ORDER:
            if k not in CHANGED: shutil.copyfile(V5.O5 + f"parts/{k}.mp4", B.PARTS + f"/{k}.mp4")
        with ThreadPoolExecutor(3) as ex: bad = [k for k, r in zip(CHANGED, ex.map(lambda k: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k]).returncode, CHANGED)) if r]
        print("PARTS DONE, failed:", bad)
    else: T3.main()
