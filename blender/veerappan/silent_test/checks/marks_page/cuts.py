import subprocess, sys, os, json, re
from concurrent.futures import ThreadPoolExecutor
S = sys.argv[1]; V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"
G = [("I", [86, 87]), ("II", [150, 155]), ("II", [171, 172, 173, 174]), ("III", [237, 238, 241, 242]), ("IV", [278, 279, 280, 281]), ("VI", [418, 419, 420, 421]), ("VI", [425]), ("VI", [443]), ("VI", [451, 452, 453]), ("VI", [460, 461]), ("VI", [464]), ("VI", [486]), ("VII", [488, 489]), ("VII", [530]), ("VII", [535, 536]), ("VIII", [546, 547]), ("VIII", [553, 554]), ("VIII", [576, 582, 588, 589]), ("VIII", [596, 597, 598]), ("IX", [638, 639]), ("X", [673]), ("XI", [720, 721, 744]), ("XI", [751, 752, 753]), ("XII", [817]), ("XII", [822, 823]), ("XII", [826, 827]), ("XII", [832]), ("End", [856])]
def run(ids):
    e = dict(os.environ, PYTHONUTF8="1", ENDTAIL="6.58", OUT=S + "/v10", CUT=",".join(map(str, ids)), CUTS=""); code = "import sys,os; sys.path.insert(0,os.getcwd()); sys.argv=['x','none']\nimport silent_test_v9 as V\nprint('TOTAL', sum(V.timed9(k)[-1][1] for k in V.B.ORDER))"
    r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, cwd=V, env=e); m = re.search(r"TOTAL ([\d.]+)", r.stdout); return float(m[1]) if m else r.stderr[-300:]
sets = [[]] + [g[1] for g in G] + [[i for g in G for i in g[1]]]
with ThreadPoolExecutor(6) as ex: R = list(ex.map(run, sets))
base = R[0]; print("base", base, "all", R[-1], "saves", base - R[-1] if isinstance(R[-1], float) else "")
o = []
for g, r in zip(G, R[1:-1]): print(g, round(base - r, 1) if isinstance(r, float) else r); o.append([g[0], g[1], round(base - r, 1)])
json.dump(dict(base=base, all=R[-1], g=o), open(S + "/marks/cuts.json", "w"))
