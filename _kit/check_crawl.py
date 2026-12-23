"""check_crawl.py: does the fine grain in a render belong to the picture, or does it crawl? (24 Dec 2026, Veerappan S03, S10)

  python check_crawl.py clip.mp4@1 clip.mp4@10 "frames/f_####.png@200" [--sheet out.png]
  @1 = second 1 of a clip, or frame 200 of an image sequence; the frame after it is used as the pair.

Every 120 px block is lined up with the next frame. "kept" = how much of its finest detail is still there:
0.8 to 1 = real detail, near 0 = grain. "grain" = how strong the part is that changes (grey levels of 255).
FLAGGED blocks (grain over 1.2, kept under 0.6) need a look at 200% (--sheet): things that move by themselves
(a shaking tree, a gate passing in front of plants, water) are flagged too, and that is fine.
Film grain added to the MP4 counts as grain (about 0.9 everywhere with noise=c0s=6): measure the PNG frames if you can."""
import sys, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); B = 120

def load(spec):
    p, at = spec.rsplit("@", 1)
    if "#" in p:
        k = re.search("#+", p).group(); out = [cv2.imread(p.replace(k, str(int(at) + i).zfill(len(k)))) for i in (0, 1)]
    else:
        v = cv2.VideoCapture(p); v.set(cv2.CAP_PROP_POS_FRAMES, round(float(at) * v.get(cv2.CAP_PROP_FPS))); out = [v.read()[1] for _ in (0, 1)]; v.release()
    if any(x is None for x in out): sys.exit(f"can't read {spec} or the frame after it")
    return out

def measure(spec):
    pair = load(spec); a, b = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) for x in pair]
    soft = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); fine = lambda x: soft(x, .6) - soft(x, 2)
    A = fine(a); f = cv2.calcOpticalFlowFarneback(soft(a, 3).astype(np.uint8), soft(b, 3).astype(np.uint8), None, .5, 5, 61, 3, 7, 1.5, 0)
    R, C = a.shape[0] // B, a.shape[1] // B; kept = np.full((R, C), np.nan); grain = kept.copy()
    for r in range(R):
        for c in range(C):
            y, x = r * B, c * B; m = np.median(f[y:y+B, x:x+B].reshape(-1, 2), 0); T = a[y:y+B, x:x+B]; u = A[y:y+B, x:x+B][10:-10, 10:-10]; best = None
            W0 = np.array([[1, 0, x + m[0]], [0, 1, y + m[1]]], np.float32); tries = [W0]
            try: tries.append(cv2.findTransformECC(soft(T, 1), soft(b, 1), W0.copy(), cv2.MOTION_AFFINE, (3, 40, 1e-4), None, 1)[1])
            except cv2.error: pass
            for W in tries:                                   # plain shift and fine alignment: the better one counts, so a slipped alignment is no grain
                v = fine(cv2.warpAffine(b, W, (B, B), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP))[10:-10, 10:-10]; n = float(np.sqrt(np.mean((u - v) ** 2) / 2))
                if best is None or n < best[0]: best = n, float(np.corrcoef(u.ravel(), v.ravel())[0, 1]) if u.std() > .05 and v.std() > .05 else 1.0
            grain[r, c], kept[r, c] = best
    return pair, kept, grain

if __name__ == "__main__":
    arg = sys.argv[1:]; sheet = None
    if "--sheet" in arg: i = arg.index("--sheet"); sheet = arg[i+1]; del arg[i:i+2]
    if not arg: sys.exit(__doc__)
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(measure, arg))
    rows = []
    for spec, (pair, kept, grain) in zip(arg, res):
        bad = sorted(np.argwhere((grain > 1.2) & (kept < .6)), key=lambda q: -grain[q[0], q[1]])
        print(f"{spec.replace(chr(92), '/').split('/')[-1]}: kept {np.nanmedian(kept):.2f} (rows top to bottom {np.nanmedian(kept, 1).round(2).tolist()}), grain {np.nanmedian(grain):.2f}, FLAGGED {len(bad)} of {kept.size}")
        for r, c in bad[:6]: print(f"   x {c*B} y {r*B}: grain {grain[r, c]:.1f}, kept {kept[r, c]:.2f}")
        if bad: r, c = bad[0]; rows.append(np.hstack([cv2.resize(p[r*B:r*B+B, max(0, min(c*B-B, p.shape[1]-4*B)):][:, :4*B], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST) for p in pair]))
    if sheet and rows: cv2.imwrite(sheet, np.vstack(rows)); print("sheet:", sheet, "(worst flagged spot of each, both frames side by side at 200%)")
