"""look.py OUT.jpg COLS clip@t,t,t ... : frames of clips (film codes or paths) with their second"""
import cv2, sys, os, numpy as np
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, N = V5.T3, V5.N; out, C = sys.argv[1], int(sys.argv[2]); I = []
for a in sys.argv[3:]:
    n, ts = a.rsplit("@", 1); p = T3.wc(n) if n in N.MOV else n; c = cv2.VideoCapture(p); tot = int(c.get(7)); fps = c.get(5) or 24
    for t in ts.split(","):
        k = min(tot - 1, int(float(t) * fps)); c.set(1, k); ok, f = c.read()
        if not ok: f = np.zeros((540, 960, 3), np.uint8)
        f = cv2.resize(f, (int(os.environ.get("W", 640)), int(os.environ.get("W", 640)) * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(f, f"{os.path.basename(n)[:26]} {t} of {tot / fps:.1f}", (8, 22), 0, .55, (0, 230, 255), 2); I.append(f)
while len(I) % C: I.append(I[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(I[i:i + C]) for i in range(0, len(I), C)]), [1, 88]); print(out, len(I))
