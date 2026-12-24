"""CH03_S08's rain: a thin, slow rain as its own see-through layer, to lay over CH03_S08_jail-wall_seasons (same length, 28 s, 672 frames, 1920x1080, 24 fps).
It rains in part 1 (0 to 7 s) and part 4 (21 to 28 s), and melts with the picture: gone in the winter and the dry heat. ProRes 4444 with alpha (straight).
Every drop falls in 1 straight line from frame to frame (nothing is drawn new per frame), 3 depths, 8 degrees of slant.
python rain_layer_s08.py <out.mov>            the layer
python rain_layer_s08.py --test <seasons clip> <out.jpg>   3 frames laid over the clip"""
import sys, os, subprocess, numpy as np, cv2
W, H, FPS, N = 1920, 1080, 24, 672; COL = (214, 224, 222); SL = np.tan(np.radians(8)); rng = np.random.default_rng(1996)
#        drops, px a frame, streak length, width (sigma), strength
DEPTH = [(520, 21, 24, .55, .20), (230, 31, 38, .70, .27), (60, 46, 60, .95, .30)]
DR = [(rng.uniform(0, W + H * SL, n), rng.uniform(0, 1, n), v * rng.uniform(.9, 1.1, n), L * rng.uniform(.75, 1.2, n), a * rng.uniform(.45, 1, n), sg) for n, v, L, sg, a in DEPTH]
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def level(i): t = i / FPS; return float(max(1 - ss((t - 6) / 2), ss((t - 20) / 2)))
def alpha(i):
    A = np.zeros((H, W), np.float32); g = level(i)
    if g <= 0: return A
    for x, p, v, L, a, sg in DR:
        C = np.zeros((H, W), np.float32); span = H + 140
        for j in range(len(x)):
            y = (p[j] * span + v[j] * i) % span - 70; q = y - L[j]; X = x[j] - y * SL; X2 = x[j] - q * SL
            cv2.line(C, (int(X * 16), int(y * 16)), (int(X2 * 16), int(q * 16)), float(a[j]), 1, cv2.LINE_AA, 4)
        A = np.maximum(A, cv2.GaussianBlur(C, (0, 0), sg) * 1.6)
    return np.clip(A * g, 0, .5)
if __name__ == "__main__":
    if sys.argv[1] == "--test":
        r = []
        for t in (3.0, 10.5, 24.5):
            f = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", sys.argv[2], "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(H, W, 3).astype(np.float32)
            a = alpha(int(t * FPS))[..., None]; r.append(f * (1 - a) + np.array(COL, np.float32) * a)
        cv2.imwrite(sys.argv[3], np.vstack(r)[..., ::-1]); sys.exit()
    out = sys.argv[1]; assert not os.path.exists(out), "never overwrite"; tmp = out + ".part.mov"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", tmp], stdin=subprocess.PIPE)
    F = np.empty((H, W, 4), np.uint8); F[..., :3] = COL
    for i in range(N): F[..., 3] = (alpha(i) * 255 + .5).astype(np.uint8); p.stdin.write(F.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, out); print("done", out, N)
