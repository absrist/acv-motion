"""Does something blink from picture to picture? (noise that a single picture never shows)
  PY blink_check.py <OUT.jpg> <every n-th> <folder with f_0001.png ... | master.mov> [more]
Takes 3 pictures in a row, every n pictures, lays the 2 neighbours over the middle one (the movement is taken out) and asks: what is brighter or darker only in the middle one?
Prints a line for each scene; OUT shows where (middle picture | heat). Under about 0.05 % over 8 = calm. Heat on calm surfaces (walls, shirts, ground) = noise; at the edge of something fast = only the movement.
Use as a module: blink(g0, g1, g2) for grey float pictures 0-255."""
import cv2, numpy as np, sys, os, re
from concurrent.futures import ThreadPoolExecutor
def warp(a, to, dis):
    u8 = lambda x: np.clip(np.sqrt(np.maximum(x, 0) * 255), 0, 255).astype(np.uint8); fl = dis.calc(u8(to), u8(a), None); h, w = to.shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(a, X + fl[..., 0], Y + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def blink(g0, g1, g2):
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s = 1.6 * g1.shape[1] / 1920 + .4; b = lambda x: cv2.GaussianBlur(x, (0, 0), s); a, m, c = b(warp(g0, g1, dis)), b(g1), b(warp(g2, g1, dis))
    q = np.maximum(np.maximum(0, m - np.maximum(a, c)), np.maximum(0, np.minimum(a, c) - m)); e = int(g1.shape[1] / 100); q[:e] = q[-e:] = 0; q[:, :e] = q[:, -e:] = 0; return q
def rd(p):
    i = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED)[:, :, :3]; return i.astype(np.float32) / (257. if i.dtype == np.uint16 else 1.)
def one(d):
    vid = os.path.isfile(d); step = int(sys.argv[2])
    if vid: v = cv2.VideoCapture(d); N = int(v.get(7)); T = list(range(2, N - 1, step)); n = N
    else: L = sorted(int(re.sub(r"\D", "", f)) for f in os.listdir(d) if re.fullmatch(r"f_\d{4}\.png", f)); have = set(L); T = [t for t in L[1::step] if t - 1 in have and t + 1 in have]; n = len(L)
    H = mid = None; a = []
    for t in T:
        if vid:
            v.set(1, t - 2); I = [v.read()[1].astype(np.float32) for _ in range(3)]
        else: I = [rd(f"{d}/f_{t + k:04d}.png") for k in (-1, 0, 1)]
        g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in I]; q = blink(*g); H = q if H is None else H + q; a.append((100 * float((q > 4).mean()), 100 * float((q > 8).mean())))
        if mid is None and t >= T[len(T) // 2]: mid = I[1]
    a = np.array(a); H /= max(1, len(T)); return re.sub(r"_frames$|\.mov$|\.mp4$", "", os.path.basename(d.rstrip("/\\"))), n, len(T), a[:, 0].mean(), a[:, 1].mean(), a[:, 1].max(), T[int(a[:, 1].argmax())], mid, H
if __name__ == "__main__":
    out, D, rows = sys.argv[1], sys.argv[3:], []
    with ThreadPoolExecutor(3) as ex:
        for nm, n, k, a6, a12, mx, at, mid, H in ex.map(one, D):
            print(f"{nm:46s} {n:4d} pictures, {k:3d} places | over 4: {a6:.3f} %  over 8: {a12:.3f} %  worst {mx:.3f} % at {at}", flush=True)
            m = cv2.resize(np.clip(mid, 0, 255).astype(np.uint8), (800, 450), interpolation=cv2.INTER_AREA); h = cv2.applyColorMap(np.clip(cv2.resize(H, (800, 450), interpolation=cv2.INTER_AREA) * 40, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO); r = np.hstack([m, h]); cv2.putText(r, f"{nm}  {a12:.3f} %", (8, 440), 0, .6, (0, 255, 255), 1, cv2.LINE_AA); rows.append(r)
    if len(rows) % 2: rows.append(np.zeros_like(rows[0]))
    cv2.imwrite(out, np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 86])
