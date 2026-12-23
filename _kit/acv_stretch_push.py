"""Make a clip with a straight camera push longer, without a new 3D render (Veerappan, 2026-12-23: Bengaluru at night, 20 s -> 31 s).
Every new frame = the nearest real frame, zoomed by the small part of the push that is missing (under half a frame's worth), so the move stays
smooth and the grain stays as strong. Only for a push (or pull) toward one point: the script measures the move first and stops if it's anything else.
  python -I acv_stretch_push.py <in.mp4> <out.mp4> <seconds>"""
import os, re, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import acv_grade as G
SRC, OUT, SEC = sys.argv[1], sys.argv[2], float(sys.argv[3]); assert not os.path.exists(OUT), "the file exists: use a new version number"
FF = G._ffmpeg(); W, H, FPS, STEP = 1920, 1080, 24, 12
r = subprocess.run([FF, "-hide_banner", "-i", SRC, "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr; N = int(re.findall(r"frame=\s*(\d+)", r)[-1]); M = int(round(SEC * FPS))
g = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", SRC, "-vf", f"select='not(mod(n,{STEP}))',scale=960:540:flags=area,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 540, 960)
lz, ctr = [0.0], []
for a, c in zip(g[:-1], g[1:]):
    p = cv2.goodFeaturesToTrack(a, 400, .01, 12); q, st, _ = cv2.calcOpticalFlowPyrLK(a, c, p, None); m, _ = cv2.estimateAffinePartial2D(p[st == 1], q[st == 1])
    lz.append(lz[-1] + np.log(np.hypot(m[0, 0], m[0, 1]))); ctr.append(np.abs(m @ np.array([480, 270, 1.]) - [480, 270]).max() * 2 / STEP)
assert max(ctr) < .1, f"the camera also moves sideways ({max(ctr):.2f} px a frame): not a straight push"
k = np.arange(len(lz)) * STEP; Z = np.polynomial.Polynomial.fit(k, lz, 7); print(f"{N} -> {M} frames, push x{np.exp(Z(N - 1) - Z(0)):.3f}, fit error {np.abs(Z(k) - lz).max() * 960:.2f} px at the edge", flush=True)
rd = subprocess.Popen([FF, "-v", "error", "-i", SRC, "-vf", "scale=in_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-threads", "8", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
cur, im = -1, None
for i in range(M):
    s = i * (N - 1) / (M - 1); j = int(np.floor(s))                                              # the real frame just before: the missing push is always a zoom in, never an empty edge
    while cur < j: im = np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3); cur += 1
    z = max(1.0, float(np.exp(Z(s) - Z(j)))); A = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]); wr.stdin.write(cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
wr.stdin.close(); print("encode", wr.wait(), OUT)
