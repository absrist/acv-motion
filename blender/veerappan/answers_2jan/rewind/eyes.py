"""Scene 78 (50:07): the forest through his own eyes. Sharp, a blink, then blurred, milky and with a second, weaker picture beside it (how a cataract looks). Test clip with the voice.
  PY -I eyes.py"""
import subprocess, numpy as np, cv2, os
cv2.setNumThreads(6); S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"; W, H = 1920, 1080
CLIP, F0, N, T0 = G + "CH10 v1/CH10_S03_edge-of-the-forest_v1.mp4", 200, 150, 3004.2      # from 50:04.2 ("Roughly where Veerappan is.") to 50:10.5
p = subprocess.run([FF, "-v", "error", "-ss", str(F0 / 24), "-i", CLIP, "-frames:v", str(N), "-vf", f"scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+accurate_rnd,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout; A = np.frombuffer(p, np.uint8).reshape(-1, H, W, 3); N = len(A); print(N, "pictures")
st = lambda t: max(0., min(1., t)) ** 2 * (3 - 2 * max(0., min(1., t)))
def key(f, K):
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= f <= b: return x + (y - x) * st((f - a) / max(1, b - a))
    return K[0][1] if f < K[0][0] else K[-1][1]
LID = [(0, 0), (66, 0), (72, 1), (75, 1), (86, .10), (92, 0), (112, .0), (118, .62), (128, .05), (N, .05)]      # 1 = shut
BAD = [(0, 0), (71, 0), (74, .72), (96, .80), (117, .84), (124, 1), (N, 1)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx / W - .5) * 2; v = yy / H; vig = np.clip(1 - .55 * np.clip((u * u * .75 + ((v - .5) * 2) ** 2 * .9) - .45, 0, 1), 0, 1)[..., None]
def lids(a):
    if a <= 0: return np.ones((H, W, 1), np.float32)
    curve = .34 * (1 - np.abs(u) ** 2.2); top = .14 - curve - .24 * (1 - a) + a * (.40 + curve * .96); bot = .90 + curve * .45 + .22 * (1 - a) - a * (.36 + curve * .43); soft = .045 + .03 * (1 - a)
    m = np.clip((v - top) / soft + .5, 0, 1) * np.clip((bot - v) / soft + .5, 0, 1); return (m * m * (3 - 2 * m))[..., None].astype(np.float32)
def see(im, b, f):
    x = im.astype(np.float32) / 255
    if b > 0:
        s = 1 + 15 * b * (1 + .06 * np.sin(f * .21)); x = cv2.GaussianBlur(x, (0, 0), s); sh = np.float32([[1, 0, 17 * b], [0, 1, -7 * b]]); gh = cv2.warpAffine(x, sh, (W, H), borderMode=cv2.BORDER_REFLECT); x = x * (1 - .36 * b) + gh * .36 * b
        br = np.clip(x - .52, 0, 1) * 1.9; sm = cv2.resize(br, (W // 8, H // 8), interpolation=cv2.INTER_AREA); hal = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 11), (W, H)); x = x + hal * np.float32([.80, .92, 1.0]) * .55 * b
        veil = np.float32([.60, .68, .71]); x = x * (1 - .34 * b) + veil * .34 * b; g = x.mean(-1, keepdims=True); x = g + (x - g) * (1 - .35 * b)
        x = x * (1 - .5 * b + .5 * b * vig)
    return x
e = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,noise=c0s=6:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "17", "-preset", "medium", S + "rewind/eyes_v.mp4"], stdin=subprocess.PIPE)
for f in range(N):
    x = see(A[f], key(f, BAD), f) * lids(key(f, LID)); o = np.clip(x * 255 + .5, 0, 255).astype(np.uint8); e.stdin.write(o.tobytes())
    if f in (40, 69, 84, 104, 140): cv2.imwrite(S + "rewind/e_%03d.png" % f, o)
e.stdin.close(); e.wait(); subprocess.run([FF, "-v", "error", "-y", "-i", S + "rewind/eyes_v.mp4", "-ss", str(T0), "-t", str(N / 24), "-i", S + "v10/voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", S + "rewind/eyes_1080.mp4"], check=True); print("done")
