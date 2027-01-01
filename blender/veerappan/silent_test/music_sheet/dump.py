import sys, os, json, importlib
V = sys.argv[1]; out = sys.argv[2]; sys.argv = ["x"]; sys.path.insert(0, os.getcwd())
M = importlib.import_module(V); T3, B = M.T3, M.B; D = {}
for k in B.ORDER:
    X = [[a, b, B.clean(x) if x else None] for a, b, x, s in B.timed(k)]; S = []; prev = None
    for z in T3.segs(k):
        m = T3.parse(z[2]); q = T3.Mov(z[2], z[1] - z[0], prev) if m else None; prev = q
        S.append([z[0], z[1], z[2], z[3], m[0] if m else None, q.a if q else None, q.sp if q else None])
    D[k] = {"start": B.start(k), "timed": X, "segs": S}
json.dump(D, open(out, "w", encoding="utf8")); print(V, {k: round(v["start"], 1) for k, v in D.items()})
