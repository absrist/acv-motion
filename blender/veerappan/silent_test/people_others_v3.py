"""The 7 other places with people, version 3 of 28 Dec 2026: VI S39 and VII S01 with the repaired walk (the shirt's hem, real legs and whole feet under long cloth). The 5 other parts are the same as in version 2.
  python people_others_v3.py film <out.mp4>"""
import os, sys, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import people_others_v2 as P2
S = P2.N.S; OLD = P2.OUTD; P2.OUTD = OUTD = S + "v6/film7/"; os.makedirs(OUTD, exist_ok=True); P2.B.PARTS = OUTD; CHANGED = ["P9", "P10"]
P2.NEWC.update({k: (f"../../v6/{k}", ()) for k in ("yout", "ygroup")})
if __name__ == "__main__":
    if sys.argv[1] == "part": [P2.T3.render(k) for k in sys.argv[2:]]
    if sys.argv[1] == "film":
        for k in P2.NEWC:
            if k not in ("yout", "ygroup"): shutil.copyfile(OLD + k + ".mp4", OUTD + k + ".mp4")
        P2.clips()
        for k in P2.P:
            if k in CHANGED: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k], check=True)
            else: shutil.copyfile(f"{OLD}/{k}.mp4", f"{OUTD}/{k}.mp4")
        t = OUTD + "list.txt"; open(t, "w").write("".join(f"file '{OUTD}/{k}.mp4'\n" for k in P2.P)); subprocess.run([P2.B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-movflags", "+faststart", sys.argv[2]], check=True); print("film", sys.argv[2])
