"""Give a ChatGPT sheet a real alpha when it came back opaque (white or a drawn checkerboard behind the views).
Background = pale, grey pixels joined to the image border; everything else is kept. (PC, 2027-01-02)

  python -I sheet_key.py <sheet.png> <out_rgba.png> [--tol 14] [--check check.jpg]
"""
import sys
import numpy as np
import cv2

src, out = sys.argv[1], sys.argv[2]
tol = float(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else 14.0
check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
if im.ndim == 3 and im.shape[2] == 4 and (im[..., 3] < 250).mean() > 0.05:
    cv2.imwrite(out, im); print("already has alpha; copied"); sys.exit(0)
bgr = im[..., :3].astype(np.float32); H, W = bgr.shape[:2]
border = np.concatenate([bgr[:4].reshape(-1, 3), bgr[-4:].reshape(-1, 3), bgr[:, :4].reshape(-1, 3), bgr[:, -4:].reshape(-1, 3)])
# the background's colours: usually one or two (a checkerboard); take the two main clusters of the border
Z = border.reshape(-1, 3); _, lab, cen = cv2.kmeans(Z, 2, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5), 3, cv2.KMEANS_PP_CENTERS)
print("background colours", cen.round(1).tolist())
d = np.min(np.stack([np.linalg.norm(bgr - c, axis=2) for c in cen]), axis=0)
sat = bgr.max(2) - bgr.min(2)
cand = ((d < tol) & (sat < 18)).astype(np.uint8)
n, cc = cv2.connectedComponents(cand, connectivity=4)
edge_labels = set(np.unique(np.concatenate([cc[0], cc[-1], cc[:, 0], cc[:, -1]]))) - {0}
bg = np.isin(cc, list(edge_labels))
# small islands of background inside the views (gaps in wheels, windows seen through) are found the same way
# only if they are big and pale: a hole bigger than 0.2% of the image that matches the background exactly
for lab_ in range(1, n):
    if lab_ in edge_labels: continue
    m = cc == lab_; area = int(m.sum())
    if area > 0.002 * H * W and d[m].mean() < tol * 0.5: bg |= m; continue
    # a smaller hole (between spokes, inside a mirror stalk) is background only if it shows BOTH checker colours:
    # white paint is one smooth colour, a drawn checkerboard alternates
    if area > 120 and len(cen) == 2 and np.linalg.norm(cen[0] - cen[1]) > 4:
        px = bgr[m]; da = np.linalg.norm(px - cen[0], axis=1); db = np.linalg.norm(px - cen[1], axis=1)
        near_a = (da < 3.5).mean(); near_b = (db < 3.5).mean()
        if near_a > 0.2 and near_b > 0.2 and near_a + near_b > 0.75: bg |= m
fg = (~bg).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
# keep only real parts: drop specks smaller than 400 px
n2, cc2, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
keep = np.zeros_like(fg)
for i in range(1, n2):
    if st[i, cv2.CC_STAT_AREA] >= 400: keep[cc2 == i] = 1
a = cv2.erode(keep, np.ones((2, 2), np.uint8)).astype(np.float32)
a = cv2.GaussianBlur(a, (3, 3), 0.7)
rgba = np.dstack([im[..., :3], (a * 255).clip(0, 255).astype(np.uint8)])
cv2.imwrite(out, rgba)
print("alpha: opaque %.3f, parts %d" % ((a > 0.5).mean(), int((st[1:, cv2.CC_STAT_AREA] >= 400).sum())))
if check:
    af = a[..., None]; o = (im[..., :3] * af + np.array([255, 0, 255]) * (1 - af)).astype(np.uint8)
    s = 1600 / W; cv2.imwrite(check, cv2.resize(o, (1600, int(H * s))), [cv2.IMWRITE_JPEG_QUALITY, 88])
