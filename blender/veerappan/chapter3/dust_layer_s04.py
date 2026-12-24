"""CH03_S04's dust: a see-through layer for the end of S03 (its last frame stands still under it). Pale dust rolls in from the bend, fills the picture, then thins until the road is there again, empty.
No blast, no fire, no wreck (shot list v1). 25 s, 600 frames, 1920x1080, 24 fps, ProRes 4444 with alpha (straight).
python dust_layer_s04.py <out.mov>      the layer
python dust_layer_s04.py --test <last frame.png> <out.jpg>     6 frames laid over the picture"""
import sys, subprocess, numpy as np, cv2
W, H, FPS, N = 1920, 1080, 24, 600; w, h = 480, 270; rng = np.random.default_rng(1993); S = 1024
def tile(cells):
    g = rng.random((cells, cells)).astype(np.float32); g = np.pad(g, 3, mode="wrap"); k = S // cells
    return cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[3 * k:3 * k + S, 3 * k:3 * k + S]
def cloud(): a = sum(tile(c) * .5 ** i for i, c in enumerate((4, 8, 16, 32, 64))); return ((a - a.min()) / (a.max() - a.min())).astype(np.float32)
A, B = cloud(), cloud(); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def smp(T, x, y): return cv2.remap(T, (x % (S - 1)).astype(np.float32), (y % (S - 1)).astype(np.float32), cv2.INTER_LINEAR)
CX, CY = .50 * w, .44 * h                                   # the bend, where the road goes out of sight
def frame(i):
    t = i / FPS; zoom = 1 + .035 * t                       # it comes towards us and drifts to the right
    x, y = (X - CX) / zoom, (Y - CY) / zoom; wob = smp(B, x * .9 + 40 - 3.0 * t, y * .9 + 200) - .5
    n = .62 * smp(A, x * 1.1 + 300 - 7.0 * t + 60 * wob, y * 1.5 + 100 + 2.4 * t + 60 * wob) + .38 * smp(B, x * 2.1 + 600 - 12. * t, y * 2.6 + 500 + 4.0 * t)
    r = np.sqrt(((X - CX) / w) ** 2 + ((Y - CY) / h * .62) ** 2); front = 1.25 * ss(t / 5.0) - .10            # the front rolls outward for 5 s
    fill = ss((front - r + .55 * (n - .5)) / .22); thin = 1 - .93 * ss((t - 8.5) / 14.5)
    a = fill * np.clip(.86 + .5 * (n - .45) + .13 * ss((t - 3.0) / 2.5), 0, .985) * np.clip(thin + (1 - thin) * 0, 0, 1); a *= 1 - (1 - thin) * .55 * ss((.62 - n) / .4)
    low = ss((Y / h - .30) / .6); a = np.clip(a + (1 - thin) * .10 * low * ss(t / 5) * (1 - ss((t - 21) / 4)), 0, .985)
    L = 150 + 62 * (n - .35) - 26 * low
    c = np.dstack([L * .925, L * .985, L * 1.0])                                            # BGR, a grey with a little earth in it
    up = lambda z: cv2.resize(z.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(up(c), 0, 255), np.clip(up(a), 0, 1)
if __name__ == "__main__":
    if sys.argv[1] == "--test":
        bg = cv2.resize(cv2.imread(sys.argv[2]), (W, H)).astype(np.float32); o = []
        for s in (1.2, 3, 6, 11, 16, 22): c, a = frame(int(s * FPS)); o.append(cv2.resize((bg * (1 - a[..., None]) + c * a[..., None]).astype(np.uint8), (854, 480), interpolation=cv2.INTER_AREA))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(o[:3]), np.hstack(o[3:])])); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgra64le", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709,format=yuva444p10le", "-c:v", "prores_ks", "-profile:v", "4444", "-alpha_bits", "8", "-qscale:v", "9",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", sys.argv[1]], stdin=subprocess.PIPE)
    g = rng.normal(0, 1, (H + 64, W + 64)).astype(np.float32)
    for i in range(N):
        c, a = frame(i); dx, dy = (i * 37) % 64, (i * 23) % 64; c = np.clip(c + 2.0 * g[dy:dy + H, dx:dx + W, None], 0, 255)
        p.stdin.write((np.dstack([c, a * 255]) * 257).astype(np.uint16).tobytes())
    p.stdin.close(); print("encode", p.wait(), N, "frames")
