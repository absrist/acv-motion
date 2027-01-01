"""pairs.py OUT.jpg COLS seconds ...: film left, timeline right"""
import sys, os, re
src = open("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test/timeline_every_shot_v1.py", encoding="utf8").read(); head = src.split("S = [s for s in TR[0]")[0]; out_, cols, T_ = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3:]]; sys.argv = ["x", "Veerappan_V8_timeline_v1", "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/v9c/film_silent.mp4", "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/ppro/x"]
exec(head); I = []
for t_ in T_:
    n = int(t_ * 24); r = shot((n - 1000, n + 1000)) if False else None
    im = np.zeros((H, W, 3), np.float32); w = []
    for j, L in enumerate(TR):
        for a, b, i, sp, p, col in L:
            if a <= n < b:
                g = grab(p, int((i + n - a) * sp + 1e-6), j > 0); w.append(os.path.basename(p)[:40])
                if g is None: continue
                if j == 0: im = g
                else: q = g[:, :, 3:] / 255; im = im * (1 - q) + g[:, :, :3] * q
    o = run(["-ss", f"{(n - .4) / 24:.5f}", "-i", film], 1280 * 720 * 3, "-vf", "format=rgb24"); f = np.frombuffer(o, np.uint8).reshape(720, 1280, 3)[:H, 120:1160].astype(np.float32); q = np.clip(np.hstack([f, im]), 0, 255).astype(np.uint8).copy(); q = cv2.resize(q, (1240, 349), interpolation=cv2.INTER_AREA); cv2.putText(q, f"{t_:.1f} {' + '.join(w)[:110]}", (4, 344), 0, .45, (255, 220, 60), 1, cv2.LINE_AA); I.append(q)
while len(I) % cols: I.append(np.zeros_like(I[0]))
cv2.imwrite(out_, np.vstack([np.hstack(I[k:k + cols]) for k in range(0, len(I), cols)])[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
