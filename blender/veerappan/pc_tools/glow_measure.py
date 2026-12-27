import cv2, numpy as np, sys
sys.path.insert(0, "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/pc_tools"); from blink_check import blink
P, F = sys.argv[1], [int(q) for q in sys.argv[2].split(",")]; R = {}
for w in ("base", "none"):
    I = [cv2.imread(f"{P}_{w}_{f:04d}.png") for f in F]
    if any(i is None for i in I): print("missing", w); sys.exit()
    g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).astype(np.float32) for i in I]; q = blink(*g); R[w] = (g[1], 100 * float((q > 4).mean()), 100 * float((q > 8).mean()), I[1].astype(np.float32))
D = np.abs(cv2.GaussianBlur(R["base"][3], (0, 0), 5) - cv2.GaussianBlur(R["none"][3], (0, 0), 5)).max(2)
print(f"blinks over 4: {R['base'][1]:.3f} -> {R['none'][1]:.3f} %, over 8: {R['base'][2]:.3f} -> {R['none'][2]:.3f} %, light {R['base'][0].mean():.1f} -> {R['none'][0].mean():.1f}, smoothed difference {D.mean():.2f}, 99.9 % {np.percentile(D, 99.9):.1f}")
