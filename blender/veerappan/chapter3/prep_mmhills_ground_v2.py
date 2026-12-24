"""v2 (24 Dec, the PC's 17:50 note): the pale field right of the temple, at about (866, 66), brought down to its neighbours' level.
The ground of M.M. Hills town for S06 v2 (Mac, 24 Dec 2026): 1 picture, 4 km wide, seen from above: earth, dry grass, small fields with their edges, and the real roads worn INTO the ground (OpenStreetMap, checked against Google Maps).
-> data_mmhills/ground_v2.png (colour) and ground_mask_v2.png (where it replaces the forest floor). The fields are placeholders, no real plot is known."""
import json, os, numpy as np, cv2
from scipy.spatial import cKDTree
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_mmhills") + "/"; N, W = 8192, 4000.0; S = N / W; rng = np.random.default_rng(79); J = json.load(open(D + "osm.json")); L = np.load(D + "land.npz")
B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32) / 255
def nz(cell, s=1.2):
    k = max(4, int(N / (cell * S))); a = B(rng.random((k, k)).astype(np.float32), s); a = cv2.resize(a, (N, N), interpolation=cv2.INTER_CUBIC); return (a - a.mean()) / a.std()
xs = (np.arange(N) + .5) / S - W / 2; ys = W / 2 - (np.arange(N) + .5) / S; X, Y = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
H = L["H"].astype(np.float32); dx = float(L["xs"][1] - L["xs"][0]); h = cv2.remap(H, (X - float(L["xs"][0])) / dx, (Y - float(L["ys"][0])) / dx, cv2.INTER_LINEAR); h = B(h, 30); gy, gx = np.gradient(h, 1 / S); sl = np.hypot(gx, gy)
n1, n2, n3, n4 = nz(170), nz(38), nz(7), nz(1.6, .8); r = np.hypot(X, Y)
open_ = np.clip(1 - (r - 1080 - 130 * n1) / 420, 0, 1) * np.clip(1 - (sl - .22 - .03 * n2) / .13, 0, 1); open_ = B(open_, 10)
# fields: bent cells of about 45 m, long side across the slope
M = 4096; q = N // M; th = np.radians(20); X_, Y_ = X[::q, ::q], Y[::q, ::q]; al = X_ * np.cos(th) + Y_ * np.sin(th); ac = -X_ * np.sin(th) + Y_ * np.cos(th); wx = al / 1.9 + 9 * cv2.resize(n2, (M, M)) + 2 * cv2.resize(n3, (M, M)); wy = ac + 9 * cv2.resize(n1, (M, M)); c = 58.0
gx_, gy_ = np.meshgrid(np.arange(-2100, 2100, c), np.arange(-2100, 2100, c * .7)); P = np.stack([gx_ + c * .5 * (np.arange(gx_.shape[0]) % 2)[:, None], gy_], -1).reshape(-1, 2) + rng.normal(0, 7.5, (gx_.size, 2)); a = .5; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
d, idx = cKDTree(P @ R).query(np.stack([wx.ravel(), wy.ravel()], 1).astype(np.float32), k=2, workers=-1); d = d.reshape(M, M, 2).astype(np.float32); idx = idx[:, 0].reshape(M, M); up = lambda z, m=cv2.INTER_LINEAR: cv2.resize(z.astype(np.float32), (N, N), interpolation=m)
TN = rng.normal(0, 1, len(P)); KN = rng.random(len(P)); w_ = lambda x, y: (int((W / 2 - y) * S) // q, int((x + W / 2) * S) // q); cid = int(idx[w_(866, 66)]); nb = np.argsort(np.hypot(*(P - P[cid]).T))[1:7]; print('field', cid, 'tone', TN[cid], 'kind', KN[cid], 'neighbours', TN[nb].round(2), KN[nb].round(2)); TN[cid] = np.median(TN[nb]) - .3; KN[cid] = min(KN[cid], .45)
edge = up(np.exp(-((d[..., 1] - d[..., 0]) / 3.6) ** 2)); tone = up(TN[idx], cv2.INTER_NEAREST); kind = up(KN[idx], cv2.INTER_NEAREST); ang = up(rng.uniform(0, 3.14, len(P))[idx], cv2.INTER_NEAREST); tone, kind = B(tone, 1.5), B(kind, 1.0)
fur = np.sin((X * np.cos(ang) + Y * np.sin(ang)) * 2 * np.pi / 3.4 + .7 * n3)                                  # furrows, 3.4 m
earth, grass, dark, dust = hx("#565649"), hx("#747459"), hx("#2e3228"), hx("#96958a")
g = np.clip(.34 + .08 * n2 + .09 * n3 + .10 * n4 + .5 * (kind > .55), 0, 1)[..., None]; o = earth * (1 - g) + grass * g; o *= np.clip(1 + .17 * tone + .06 * n4 + .04 * n2 + .08 * fur * (kind < .5), .5, 1.6)[..., None]; e = np.clip(edge * (.75 + .35 * n3), 0, 1)[..., None]; o = o * (1 - .62 * e) + dark * .62 * e
del wx, wy, d, idx, edge, tone, kind, ang, fur, g
roads = np.zeros((N, N), np.float32); yard = np.zeros((N, N), np.float32); px = lambda p: np.round((np.array(p, float) * (1, -1) + W / 2) * S * 16).astype(np.int32)
for w in J["ways"]:
    if w["kind"].startswith("road") and len(w["pts"]) > 1:
        main = w["kind"].split(":")[1] in ("primary", "secondary", "tertiary"); cv2.polylines(roads, [px(w["pts"])], False, 1.0 if main else .8, max(1, round((6.4 if main else 3.8) * S)), cv2.LINE_AA, 4)
        if min(np.hypot(*np.array(w["pts"]).T)) < 620: cv2.polylines(yard, [px(w["pts"])], False, 1.0, round(34 * S), cv2.LINE_AA, 4)
yard = np.clip(B(yard, 14) * 1.2 + .22 * n2 + .12 * n3 - .30, 0, 1) * np.clip(1 - (r - 560) / 200, 0, 1); o = o * (1 - .60 * yard[..., None]) + hx("#6b6c61") * (1 + .10 * n4 + .08 * n3)[..., None] * .60 * yard[..., None]
sh = np.clip(B(roads, 5) * 1.5 + .25 * n3 * (B(roads, 6) > .05), 0, 1)[..., None]; o = o * (1 - .45 * sh) + hx("#63655a") * .45 * sh; rd = np.clip(B(roads, 1.3) * (1 + .08 * n3), 0, 1)[..., None]; o = o * (1 - .88 * rd) + dust * (1 + .06 * n4 + .05 * n3)[..., None] * .88 * rd
cv2.imwrite(D + "ground_v2.png", (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)); mask = np.maximum(open_, np.clip(B(roads, 3) * 1.6, 0, 1)) * np.clip((W / 2 - 40 - np.maximum(abs(X), abs(Y))) / 60, 0, 1); cv2.imwrite(D + "ground_mask_v2.png", (np.clip(mask, 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(D + "ground_preview_v2.jpg", cv2.resize((np.clip(o * (.35 + .65 * mask[..., None]), 0, 1) * 255).astype(np.uint8)[2048:6144, 2048:6144], (1500, 1500), interpolation=cv2.INTER_AREA)); print("ok")
