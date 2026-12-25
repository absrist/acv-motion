"""Stretch a slow camera move to a longer time without a new render (Mac, 25 Dec 2026): python -I stretch_clip.py <in.mp4> <out.mp4> <frames>
In-between frames are made from the movement between 2 real ones (optical flow), so nothing repeats and nothing is a double picture. Only for slow moves (under about 3 px a frame) with no rain, dust or people."""
import cv2, os, subprocess, sys, numpy as np
src, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); assert not os.path.exists(out), "exists: " + out
c = cv2.VideoCapture(src); W, H, m = int(c.get(3)), int(c.get(4)), int(c.get(7)); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); g = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
w = subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
a = c.read()[1]; b = c.read()[1]; i = 0; fl = None; top = 0
for j in range(n):
    x = j * (m - 1) / (n - 1); k = min(int(x), m - 2); t = x - k
    while i < k: a, b, i, fl = b, c.read()[1], i + 1, None
    if t < .02: q = a
    elif t > .98: q = b
    else:
        if fl is None: fl = cv2.GaussianBlur(dis.calc(g(a), g(b), None), (0, 0), 3); top = max(top, float(np.percentile(np.abs(fl), 99)))
        p = lambda im, s: cv2.remap(im, X + s * fl[..., 0], Y + s * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        q = np.clip((1 - t) * p(a, -t) + t * p(b, 1 - t) + .5, 0, 255).astype(np.uint8)
    w.stdin.write(q.tobytes())
w.stdin.close(); print("done", out, n, "frames, encode", w.wait(), f"| biggest move {top:.1f} px a frame")
