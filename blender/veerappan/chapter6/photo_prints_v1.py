"""real photos as old prints for the board: crop, grey, faded, white border; the face itself is never changed (no AI, no retouching)"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/people/"; TX = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter6/tex/"; rn = np.random.default_rng(8)
lb = Image.open(TX + "label_1986.png").convert("RGB"); print("label", lb.size); W, H = 720, 1040; b = 40
def pr(name, src, box, gam=1.0):
    a = cv2.imread(D + src); h, w = a.shape[:2]; x0, y0, x1, y1 = [int(q * s) for q, s in zip(box, (w, h, w, h))]; a = a[y0:y1, x0:x1]; iw, ih = W - 2 * b, H - 2 * b; r = iw / ih; h, w = a.shape[:2]
    if w / h > r: c = int(h * r); o = (w - c) // 2; a = a[:, o:o + c]
    else: c = int(w / r); a = a[:c]
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); print(name, "own size", a.shape[1], "x", a.shape[0]); g = cv2.resize(g, (iw, ih), interpolation=cv2.INTER_CUBIC if a.shape[1] < iw else cv2.INTER_AREA); lo, hi = np.percentile(g, (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1) ** gam; g = 26 + 178 * g
    n = cv2.GaussianBlur(rn.normal(0, 1, g.shape).astype(np.float32), (0, 0), 1.1) * 13; y, x = np.mgrid[0:ih, 0:iw]; g = (g + n) * (1 - .20 * (((x / iw - .5) ** 2 + (y / ih - .5) ** 2) * 2)); p = np.full((H, W), 214, np.float32) + cv2.GaussianBlur(rn.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) * 4; p[b:b + ih, b:b + iw] = g; p = np.clip(p, 0, 255); cv2.imwrite(D + f"prints/{name}.png", np.dstack([p * .90, p * .97, p]).astype(np.uint8))
def label(name, text):
    im = Image.fromarray(np.clip(np.asarray(lb.resize((lb.width, lb.height)), np.float32) * 0 + np.median(np.asarray(lb), (0, 1)) + cv2.GaussianBlur(rn.normal(0, 1, (lb.height, lb.width, 1)).astype(np.float32), (0, 0), 1.2)[..., None] * 6, 0, 255).astype(np.uint8)); s = int(lb.height * .52); d = ImageDraw.Draw(im)
    while True:
        f = ImageFont.truetype(TX + "../../silent_test/SpecialElite-Regular.ttf", s); w = d.textlength(text, font=f)
        if w < lb.width * .70: break
        s -= 2
    d.text((lb.width * .24, lb.height / 2), text, font=f, fill=(38, 36, 32), anchor="lm"); im.save(D + f"prints/label_{name}.png")
pr("veerappan_old", "testonly/veerappan_afp_203.jpg", (0, 0, 1, .955), .9)
pr("nagappa", "testonly/nagappa_150.jpg", (0, 0, 1, 1)); pr("rajkumar", "free/rajkumar_a2movies_5.jpg", (.10, 0, .98, 1)); pr("gopal", "free/gopal_2006.jpg", (0, .05, 1, 1), .85); pr("karunanidhi", "free/karunanidhi_2005.jpg", (.08, .02, .94, .9)); pr("krishna", "free/smkrishna_2011.jpg", (0, 0, 1, 1), .85); pr("vijaykumar", "free/vijaykumar_2012.jpg", (.22, 0, .92, 1)); pr("srinivas", "free/srinivas_display10.jpg", (.34, .17, .82, .66))
for n, t in (("nagappa", "H. NAGAPPA"), ("rajkumar", "RAJKUMAR"), ("gopal", "R. R. GOPAL"), ("karunanidhi", "M. KARUNANIDHI"), ("krishna", "S. M. KRISHNA"), ("vijaykumar", "K. VIJAY KUMAR"), ("srinivas", "P. SRINIVAS")): label(n, t)
import glob
q = sorted(glob.glob(D + "prints/[!l]*.png")); cv2.imwrite(D + "prints_sheet.jpg", np.hstack([cv2.resize(cv2.imread(x), (230, 332), interpolation=cv2.INTER_AREA) for x in q])); print([x.replace("\\", "/").split("/")[-1] for x in q])
