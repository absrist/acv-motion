"""line_check_v1.py picture.png [folder ...] : looks for a straight, faint, level or upright line across a FLAT part of a picture: a bare horizon where the far ground is a little darker than the sky, the edge of a glow card, a seam in a wall.
At small size and by eye these stay hidden; on a dark screen they show. Found in the town out of focus (XI S04) on 27 Dec 2026. Needs numpy and PIL. A real edge of a wall, a table or a door is reported too: look at the place it names.
Cure for a horizon: chapter6/air_match_v1.py with K=1.0 MOST=1."""
import sys, os, glob, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
def look(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32).mean(2); h, w = a.shape; g = max(1, h // 360); out = []
    for ax in (0, 1):
        q = a if ax == 0 else a.T; H, W = q.shape; r = lambda k: q[12 * g + k * g:H - 12 * g + k * g]
        up, dn, up2, dn2 = r(-2), r(2), r(-8), r(8); d = dn - up; flat = (abs(up - up2) < .8) & (abs(dn - dn2) < .8) & (abs(d) > .9) & (abs(d) < 14); s = np.sign(d); c = np.maximum((flat & (s > 0)).sum(1), (flat & (s < 0)).sum(1)) / W; y = int(c.argmax())
        if c[y] > .22: out.append(("level" if ax == 0 else "upright", "over %d%% of the picture" % round(100 * float(c[y])), "at %d of %d" % (y + 12 * g, H), "step %.1f of 255" % float(np.median(d[y][flat[y]]))))
    return p, out
if __name__ == "__main__":
    F = [f for a in sys.argv[1:] for f in (sorted(glob.glob(os.path.join(a, "*.png"))) if os.path.isdir(a) else [a])]
    with ThreadPoolExecutor(8) as ex:
        for p, o in ex.map(look, F):
            for x in o: print("LINE", os.path.basename(os.path.dirname(os.path.abspath(p))) + "/" + os.path.basename(p), *x)
    print("LINES DONE", len(F), "pictures")
