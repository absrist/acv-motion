import sys; sys.path.insert(0,"C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/am")
from edlib import *
edit(V+"silent_test/people_xii_v1.py",[
('''        open(o + ".txt", "w").write("".join(f"file '{f}'\\nduration {st / 24:.7f}\\n" for f in fr)); r = subprocess.run([B.FF, "-v", "error", "-y", "-r", str(24 // st), "-f", "concat", "-safe", "0", "-i", o + ".txt", "-filter_complex", f"[0:v]setpts=N/{24 // st}/TB,minterpolate=''',
 '''        nr = [int(os.path.basename(f)[2:6]) for f in fr]; open(o + ".txt", "w").write("".join(f"file '{f}'\\nduration {(b - a) / 24:.7f}\\n" for f, a, b in zip(fr, nr, nr[1:] + [nr[-1] + 1])))      # every picture stands until the next one that was rendered; the pictures between them are worked out
        r = subprocess.run([B.FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", o + ".txt", "-filter_complex", f"[0:v]minterpolate='''),
])
