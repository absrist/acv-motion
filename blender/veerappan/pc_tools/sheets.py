# sheets.py CHAPTER ... : every picture of a chapter in film order, start and end side by side, its name above, its words below. For the "user's eyes" check (27 Dec)
import sys, os, re, textwrap
from concurrent.futures import ThreadPoolExecutor
H = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/silent_test"; sys.path.insert(0, H); os.chdir(H)
import build_silent_test_v3 as T, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = T.B; M = "S:/ACViO/Veerappan - The Man The Forest Hid/10 Exports/Review Drafts/Veerappan_silent_test_v4.mp4"; O = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/eye/"; FN = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/"
f1 = ImageFont.truetype(FN + next(x for x in os.listdir(FN) if "ourier" in x and "old" in x and x.lower().endswith(".ttf")), 19); f2 = ImageFont.truetype(FN + next(x for x in os.listdir(FN) if "ourier" in x and "old" in x and x.lower().endswith(".ttf")), 21)
W, HH, ROW = 480, 270, 6
def grab(ts):
    c = cv2.VideoCapture(M); r = []
    for t in ts: c.set(cv2.CAP_PROP_POS_FRAMES, round(t * 24)); ok, im = c.read(); r.append(cv2.resize(im[0:586, 120:1160], (W, HH), interpolation=cv2.INTER_AREA) if ok else np.zeros((HH, W, 3), np.uint8))
    return r
for k in sys.argv[1:]:
    S = [s for s in T.segs(k) if s[2] != "K"]; t0 = B.start(k); ts = [(t0 + s[0] + min(.9, (s[1] - s[0]) * .3), t0 + s[1] - min(.7, (s[1] - s[0]) * .2)) for s in S]; flat = [t for p in ts for t in p]; n = max(1, len(flat) // 6 + 1)
    with ThreadPoolExecutor(6) as ex: G = [g for part in ex.map(grab, [flat[i:i + n] for i in range(0, len(flat), n)]) for g in part]
    per = 3 * ROW
    for q in range(0, len(S), per):
        part = S[q:q + per]; rows = (len(part) + 2) // 3; im = Image.new("RGB", (W * 6 + 40, rows * (HH + 76)), (8, 10, 10)); d = ImageDraw.Draw(im)
        for i, s in enumerate(part):
            x, y = (i % 3) * (W * 2 + 20), (i // 3) * (HH + 76); a, b = G[2 * (q + i)], G[2 * (q + i) + 1]; im.paste(Image.fromarray(cv2.cvtColor(np.hstack([a, b]), cv2.COLOR_BGR2RGB)), (x, y + 24)); d.text((x + 4, y + 2), f"{k} {s[4] or '-'} | {s[2]} | {s[1] - s[0]:.1f}s", font=f1, fill=(255, 176, 84)); w = textwrap.wrap(s[3] or "", 78)[:2]; [d.text((x + 4, y + 24 + HH + 2 + 23 * j), l, font=f2, fill=(235, 235, 228)) for j, l in enumerate(w)]
        p = f"{O}{k}_{q // per + 1}.jpg"; im.save(p, quality=88); print(p, im.size, len(part))
