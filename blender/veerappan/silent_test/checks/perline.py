"""perline.py CHAPTER [from to] : 1 picture for every spoken line of the silent film (v5 part), taken at 60% of the line, with its words and the picture code under it"""
import cv2, sys, os, numpy as np, textwrap
from PIL import Image, ImageDraw, ImageFont
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path.insert(0, V + "silent_test"); import importlib, os; V5 = importlib.import_module(os.environ.get('MOD', 'silent_test_v6'))
T3, B, N, S = V5.T3, V5.B, V5.N, V5.S; mm = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"
ch = sys.argv[1]; a0, a1 = (float(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1e9); O = S + "v6/lines/"; os.makedirs(O, exist_ok=True); P = os.environ.get("PARTS", S + "v5/parts")
c = cv2.VideoCapture(f"{P}/{ch}.mp4"); fps = c.get(5); segs = T3.segs(ch); W, H, CAP, C, R = 512, 288, 74, 5, 5; f1 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17); f2 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); I = []
for q, e, w, *_ in B.timed(ch):
    if not w or q < a0 or q > a1: continue
    t = q + .6 * (e - q); c.set(1, int(t * fps)); ok, f = c.read()
    if not ok: continue
    s = next((x for x in segs if x[0] - .01 <= t < x[1] + .01), None); im = Image.new("RGB", (W, H + CAP), (18, 18, 18)); im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (0, 0)); d = ImageDraw.Draw(im)
    for k, l in enumerate(textwrap.wrap(w, 58)[:3]): d.text((6, H + 3 + 19 * k), l, font=f1, fill=(245, 240, 225))
    d.text((6, H + 58), f"{ch} {mm(q)}  {s[2][:40] if s else ''}  (+{t - s[0]:.1f} of {s[1] - s[0]:.1f} s)", font=f2, fill=(120, 200, 190)); I.append(np.array(im)[:, :, ::-1])
n = C * R; out = []
for i in range(0, len(I), n):
    J = I[i:i + n]; J += [np.zeros_like(I[0])] * (-len(J) % C); p = f"{O}{ch}_{i // n}.jpg"; cv2.imwrite(p, np.vstack([np.hstack(J[k:k + C]) for k in range(0, len(J), C)]), [1, 88]); out.append(p)
print(len(I), "lines", *out)
