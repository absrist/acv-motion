"""How the new cards come and go: 41:33 to 42:33 of version 8 with the user's voice (test clip for the page).  PY -I sample.py"""
import subprocess, numpy as np, cv2
cv2.setNumThreads(6); S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; W, H = 1920, 1080; T0, T1 = 2492.4, 2553.6; N = round((T1 - T0) * 24); L = S + "cards/v9/ans/"
rd = subprocess.Popen([FF, "-v", "error", "-ss", str(T0), "-i", S + "v10/film_silent.mp4", "-frames:v", str(N), "-vf", "crop=1040:584:120:0,scale=1920:1080:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=1280:720:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "18", "-preset", "medium", S + "cards/sample_v.mp4"], stdin=subprocess.PIPE)
CUE = [("t_dinA", 2494.4, 2501.9), ("t_dinB", 2496.5, 2501.9), ("t_erodeA", 2511.25, 2516.5), ("t_erodeB", 2513.6, 2516.5), ("t_nov", 2525.45, 2530.9), ("s60a", 2533.1, 2536.75), ("t_21", 2547.05, 2553.0), ("t_21b", 2551.3, 2553.0)]
lay = {}
for n, *_ in CUE: a = cv2.imread(L + n + ".png", cv2.IMREAD_UNCHANGED).astype(np.float32); lay[n] = (a[..., :3] * (a[..., 3:] / 255), a[..., 3:] / 255)
e = lambda t: max(0., min(1., t)) ** 2 * (3 - 2 * max(0., min(1., t))); book = cv2.imread(S + "v9pics/book_dinakar.png"); hold = None
for i in range(N):
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = T0 + i / 24; im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if 2493.83 <= t < 2502.27:
        u = e((t - 2493.85) / 8.4) ; z = 1 + .07 * u; M = np.float32([[z, 0, -(z - 1) * 1180], [0, z, -(z - 1) * 560]]); im = cv2.warpAffine(book, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if 2530.5 <= t <= 2531.2: hold = im.copy()
    if 2532.85 <= t < 2536.97 and hold is not None: im = hold
    f_ = max(0., min(e((t - 2532.9) / .6), e((2537.1 - t) / .25)))
    if f_ > .02 and hold is not None and 2532.85 <= t < 2536.97: im = cv2.GaussianBlur(im, (0, 0), max(.3, 11 * f_))
    x = im.astype(np.float32)
    for n, a, z in CUE:
        o = min(e((t - a) / .45), e((z + .35 - t) / .35))
        if o > 0:
            c, q = lay[n]; dy = (1 - e((t - a) / .45)) * 9
            if dy > .05: M = np.float32([[1, 0, 0], [0, 1, dy]]); c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE); q = cv2.warpAffine(q, M, (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None]
            x = x * (1 - q * o) + c * o
    o_ = np.clip(x + .5, 0, 255).astype(np.uint8); wr.stdin.write(o_.tobytes())
    if i in (120, 200, 500, 800, 1010, 1380, 1440): cv2.imwrite(S + "cards/sm_%04d.jpg" % i, cv2.resize(o_, (960, 540), interpolation=cv2.INTER_AREA), [1, 88])
wr.stdin.close(); wr.wait(); rd.stdout.close(); rd.wait()
subprocess.run([FF, "-v", "error", "-y", "-i", S + "cards/sample_v.mp4", "-ss", str(T0), "-t", str(N / 24), "-i", S + "v10/voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", S + "cards/sample_720.mp4"], check=True); print("done", N)
