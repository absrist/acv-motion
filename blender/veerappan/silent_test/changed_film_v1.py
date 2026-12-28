"""A small film of only the changed passages, with the user's own voice under them and a label on each (user, 28 Dec: 1 small moving film of what changed). The list of passages is in the code.   python -I changed_film_v1.py OUT.mp4 SHEET.jpg   (cwd = silent_test; needs the parts of silent_test_v9.py in S/v9c/parts and the voice S/v8/voice8.wav; PC, 29 Dec 2026)"""
"""What changed in the night to 29 December: the changed passages of version 8 with the user's own voice, 1 film (PY, run in V/silent_test).
  changed_film.py OUT.mp4 SHEET.jpg"""
import sys, os, subprocess, importlib; sys.path.insert(0, os.getcwd())
OUT, SHEET = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); assert not os.path.exists(OUT), OUT
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
M = importlib.import_module("silent_test_v8"); T3 = sys.modules["build_silent_test_v3"]; B = sys.modules["build_silent_test_v1"]
S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; f1 = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 26)
at = lambda h, m, s: h * 3600 + m * 60 + s
P = [("Open", at(0, 1, 41.84), at(0, 1, 57.15), "The title now fades out to black"),
     ("V", at(0, 25, 34.0), at(0, 25, 43.8), "The pot now comes with his salary"),
     ("VI", 0, 0, "Real rings on the water", "voice"),
     ("VIII", at(0, 40, 32.08), at(0, 40, 40.9), "New picture: an evidence tag, tied to nothing"),
     ("IX", at(0, 45, 41.42), at(0, 45, 44.68), "The bus leaves, and he noticed nothing"),
     ("IX", at(0, 47, 14.2), at(0, 47, 20.1), "New picture: her letter, closed"),
     ("XII", at(0, 59, 18.6), at(0, 59, 34.0), "The lamp now goes out: we don't pick"),
     ("End", at(1, 2, 24.94), None, "New picture: the police post is really gone")]
MORE = {"End": [(at(1, 2, 39.04), "New last picture: a lamp, and the day goes dark")], "XII": [(at(0, 59, 26.51), "The camera now reaches his empty player")]}      # a 2nd label inside a passage
import even_v1 as EV; N = sys.modules["v3_pictures"]
def shot(k, code):
    Q = [z for z in EV.apply(T3, N, B, k, T3.segs(k)) if (T3.parse(z[2]) or [""])[0] == code]; assert Q, (k, code); return B.start(k) + Q[0][0], B.start(k) + Q[-1][1]
import wave
w = wave.open(S + "v8/voice8.wav"); sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth(); assert sw in (2, 3), sw
def voice(a, b):
    w.setpos(min(w.getnframes(), int(a * sr))); z = w.readframes(int((b - a) * sr)); d = (np.frombuffer(z, np.int16) if sw == 2 else np.frombuffer(z, np.uint8).reshape(-1, 3)[:, 1:].copy().view(np.int16)).reshape(-1, ch).astype(np.float32); n = int(.06 * sr); e = np.ones(len(d), np.float32)
    if len(d) > 2 * n: e[:n] = np.linspace(0, 1, n); e[-n:] = np.linspace(1, 0, n)
    return (d * e[:, None]).astype(np.int16)
def label(t):
    i = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(i); x0, y0, x1, y1 = d.textbbox((0, 0), t, font=f1); W = x1 - x0 + 36; d.rounded_rectangle((138, 526, 138 + W, 570), 5, fill=(17, 25, 23, 225), outline=(255, 200, 140, 200)); d.text((156, 532), t, font=f1, fill=(255, 214, 160, 255)); a = np.asarray(i).astype(np.float32); return a[:, :, 2::-1], a[:, :, 3:] / 255
tmp = OUT[:-4] + ".pic.mp4"; e = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], stdin=subprocess.PIPE); A = []; n = 0; sh = []; black = np.zeros((720, 1280, 3), np.uint8)
def put(f): global n; e.stdin.write(f.tobytes()); n += 1
def pause(k): [put(black) for _ in range(k)]; A.append(np.zeros((round(k / 24 * sr), ch), np.int16))
pause(8)
for p in P:
    k, a, b, t = p[:4]
    if len(p) > 4: a, b = shot(k, p[4])
    t0 = B.start(k)
    if b is not None:      # never into the next line
        nx = [t0 + x[0] for x in B.timed(k) if x[2] and b - 1.5 < t0 + x[0] < b + .1 and t0 + x[1] > b + .3]; b = min([b] + [y - .10 for y in nx])
    c = cv2.VideoCapture(S + f"v9c/parts/{k}.mp4"); i0 = round((a - t0) * 24); i1 = int(c.get(7)) if b is None else round((b - t0) * 24); c.set(1, i0); LB = [(0, *label(t))] + [(round((x - t0) * 24) - i0, *label(y)) for x, y in MORE.get(k, [])]; last = None; v0 = n
    for i in range(i0, i1):
        ok, f = c.read()
        if not ok: break
        j = i - i0; j1, rgb, al = [z for z in LB if z[0] <= j][-1]; o = min(1, (j - j1) / 6) * min(1, max(0, (84 - j + j1) / 10)); last = f.copy()
        if o > 0: f = (f * (1 - al * o) + rgb * al * o).clip(0, 255).astype(np.uint8)
        put(f)
        if j in [z[0] + 40 for z in LB]: sh.append((t, f.copy()))
        if j == (i1 - i0) - 14: sh.append((t, f.copy()))
    V_ = voice(a, a + (n - v0) / 24); A.append(V_); miss = round((n - v0) / 24 * sr) - len(V_)
    if miss > 0: A.append(np.zeros((miss, ch), np.int16))      # the voice file ends before the picture: silence, so nothing is cut off
    if b is None and i1 < round(B.timed(k)[-1][1] * 24) + 60:      # the film's last picture runs on after the last word (not when the part was built with ENDTAIL: then it's already in it)
        x = cv2.VideoCapture(T3.wc("LAMP")); L = int(x.get(7)); Z = next(z for z in EV.apply(T3, N, B, k, T3.segs(k)) if (T3.parse(z[2]) or [""])[0] == "LAMP"); done = round(Z[1] * 24) - round(Z[0] * 24); x.set(1, done); base = last.copy(); base[585:, :] = 0; v1 = n
        for i in range(done, L):
            ok, f = x.read()
            if not ok: break
            g = base.copy(); g[:585, 120:1160] = f[:585, :1040]; put(g)
            if i in (done + 20, L - 60, L - 4): sh.append(("the end", g.copy()))
        A.append(np.zeros((round((n - v1) / 24 * sr), ch), np.int16))
    print("%-5s %7.2f to %7.2f  %5.1f s  %s" % (k, a, a + (n - v0) / 24, (n - v0) / 24, t), flush=True); pause(12)
e.stdin.close(); e.wait(); wv = OUT[:-4] + ".wav"; q = wave.open(wv, "wb"); q.setnchannels(ch); q.setsampwidth(2); q.setframerate(sr); q.writeframes(np.concatenate(A).tobytes()); q.close()
subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-i", wv, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True); os.remove(tmp); os.remove(wv); print("film", n / 24, "s", round(os.path.getsize(OUT) / 1e6, 1), "MB")
im = [cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA) for t, f in sh]
while len(im) % 4: im.append(im[0] * 0)
cv2.imwrite(SHEET, np.vstack([np.hstack(im[i:i + 4]) for i in range(0, len(im), 4)]), [1, 90])
