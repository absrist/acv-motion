"""The small film of the pictures changed early (27 Dec 2026), version 2 of 28 Dec: the march, her voice and the bus stop with the repaired scenes (see silent_test_v6.py). The 12 other parts are the same.
  python new_pictures_28dec_v2.py part <N3 ...> | film <out.mp4>"""
import os, sys, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import silent_test_v6 as V6
import new_pictures_27dec_v1 as P1
OLD = P1.OUTD; OUTD = V6.O6 + "new/"; os.makedirs(OUTD, exist_ok=True); P1.OUTD = P1.B.PARTS = OUTD; CHANGED = ["N3", "N3b", "N7"]
if __name__ == "__main__":
    if sys.argv[1] == "part": [P1.T3.render(k) for k in sys.argv[2:]]
    if sys.argv[1] == "film":
        for k in P1.P:
            if k in CHANGED: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "part", k], check=True)
            else: shutil.copyfile(f"{OLD}/{k}.mp4", f"{OUTD}/{k}.mp4")
        t = OUTD + "list.txt"; open(t, "w").write("".join(f"file '{OUTD}/{k}.mp4'\n" for k in P1.P)); subprocess.run([P1.B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-movflags", "+faststart", sys.argv[2]], check=True); print("film", sys.argv[2])
