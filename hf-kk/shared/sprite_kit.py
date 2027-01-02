"""Words as small pictures (Kannada Klub, Jan 2 2027): text set by Chrome (so Kannada joins correctly), cut out with PIL.
px(text, size): pixel letters for the 1995 computer look (1-bit, blown up with image-rendering: pixelated).
mask(text, size, font, stretch, weight): a clean black and white mask, for 3D letters.
Chrome headless shell renders everything that is missing in one go; sizes are kept in a json beside the pictures."""
import hashlib, html, json, os, subprocess, tempfile
from PIL import Image
import numpy as np
SH = "C:/Users/ACV/AppData/Local/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-win64/chrome-headless-shell.exe"
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "kannada").replace("\\", "/")


def shoot(items, dsf=4):
    """items: [(text, css, cell w, cell h)] all with the same cell size -> list of grey arrays (255 = ink)"""
    cw, ch = items[0][2:4]; cols = max(1, min(int(7000 / cw / dsf), 12)); per = cols * max(1, int(7000 / ch / dsf)); out = []
    for o in range(0, len(items), per):
        part = items[o:o + per]; rows = -(-len(part) // cols)
        body = "".join(f'<div style="left:{i % cols * cw}px;top:{i // cols * ch}px;width:{cw}px;height:{ch}px;{c}">{html.escape(t)}</div>' for i, (t, c, _, _) in enumerate(part))
        doc = f"""<!doctype html><meta charset=utf-8><style>@font-face{{font-family:AK;src:url(file:///{FD}/AnekKannada.ttf);font-weight:100 800;font-stretch:75% 125%}}@font-face{{font-family:NK;src:url(file:///{FD}/NotoSansKannada.ttf);font-weight:100 900;font-stretch:62.5% 100%}}@font-face{{font-family:UB;src:url(file:///{FD}/Unbounded.ttf);font-weight:200 900}}@font-face{{font-family:GS;src:url(file:///{FD}/GoogleSans.ttf);font-weight:400 700}}@font-face{{font-family:AN;src:url(file:///{FD}/Anton.ttf)}}
*{{margin:0;padding:0}}body{{background:#fff;color:#000}}div{{position:absolute;white-space:pre;overflow:hidden;box-sizing:border-box;padding-left:8px}}</style>{body}"""
        d = tempfile.mkdtemp(); h = os.path.join(d, "a.html"); open(h, "w", encoding="utf-8").write(doc); p = os.path.join(d, "a.png")
        subprocess.run([SH, "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--force-device-scale-factor={dsf}", f"--window-size={cols * cw},{rows * ch}", "--virtual-time-budget=4000", f"--screenshot={p}", "file:///" + h.replace("\\", "/")], capture_output=True, timeout=90)
        a = 255 - np.asarray(Image.open(p).convert("L"))
        for i in range(len(part)):
            x, y = i % cols * cw * dsf, i // cols * ch * dsf; out.append(a[y:y + ch * dsf, x:x + cw * dsf])
    return out


class Sprites:
    def __init__(self, folder):
        self.d = folder; os.makedirs(folder, exist_ok=True); self.f = os.path.join(folder, "sizes.json")
        self.s = json.load(open(self.f, encoding="utf-8")) if os.path.exists(self.f) else {}; self.q = {}

    def px(self, text, size=32, color="#000000", weight=700, stretch=100, fam="AK", th=.46):
        """-> (file name, width, height) in low-res pixels; None for the size while it still has to be drawn"""
        k = f"{text}|{size}|{color}|{weight}|{stretch}|{fam}|{th}"; n = "px_" + hashlib.md5(k.encode()).hexdigest()[:10] + ".png"
        if k in self.s: return (n, *self.s[k])
        self.q[k] = (n, text, size, color, weight, stretch, fam, th); return (n, round(len(text) * size * .6), round(size * 1.45))

    def draw(self):
        g = {}
        for k, v in self.q.items(): g.setdefault(v[2], []).append((k, v))
        for size, L in g.items():
            ch = round(size * 1.45); cw = max(60, round(size * 1.15 * max(len(v[1]) for _, v in L)) + 24)
            A = shoot([(v[1], f"font:{v[4]} {size}px/{ch}px {v[6]};font-stretch:{v[5]}%", cw, ch) for _, v in L], 4)
            for (k, v), a in zip(L, A):
                lo = np.asarray(Image.fromarray(a).resize((a.shape[1] // 4, a.shape[0] // 4), Image.BOX)) / 255 > v[7]
                xs = np.where(lo.any(0))[0]
                if not len(xs): print("empty", v[1]); continue
                lo = lo[:, max(0, xs[0]):xs[-1] + 1]; c = tuple(int(v[3][i:i + 2], 16) for i in (1, 3, 5)); im = np.zeros((*lo.shape, 4), np.uint8); im[lo] = (*c, 255)
                Image.fromarray(im).save(os.path.join(self.d, v[0])); self.s[k] = [lo.shape[1], lo.shape[0]]
        n = len(self.q); self.q = {}; json.dump(self.s, open(self.f, "w", encoding="utf-8"), ensure_ascii=False); return n


if __name__ == "__main__":
    import sys
    S = Sprites(sys.argv[1]); T = ["Password-u", "ಮರ್ತೋಯ್ತು!", "ಹತ್", "ದಿನ", "ರಜೆ,", "ಹೆಸ್ರೇ", "laptop-ಏ", "ಸೋಮವಾರ", "ಒಂಬತ್ತು,", "ಸಂಕ್ರಾಂತಿ", "ಹುಟ್ಟಬ್ಬ", "ಹೇಳ್ಬೇಡಿ", "ನೋಡ್ತಿದಾರೆ,", "ಕಣ್", "ಹೊಡೀತಿತ್ತು"]
    for t in T:
        for z in (26, 32, 40): S.px(t, z)
    for t in ("monday.exe", "ಶುರು", "9:00", "OK", "boss_handshake.gif (Not Responding)"): S.px(t, 13, fam="GS", weight=500); S.px(t, 14, fam="AK", weight=600)
    print(S.draw()); y = 10; im = Image.new("RGB", (1900, 1500), "#c0c0c0")
    for z, k in ((26, 5), (32, 4), (40, 3)):
        x = 10
        for t in T:
            n, w, h = S.px(t, z); i = Image.open(os.path.join(S.d, n)).resize((w * k, h * k), 0)
            if x + w * k > 1880: x = 10; y += h * k
            im.paste(i, (x, y), i); x += w * k + 30
        y += h * k + 10
    for f, z, wt in (("GS", 13, 500), ("AK", 14, 600)):
        x = 10
        for t in ("monday.exe", "ಶುರು", "9:00", "OK", "boss_handshake.gif (Not Responding)"):
            n, w, h = S.px(t, z, fam=f, weight=wt); i = Image.open(os.path.join(S.d, n)).resize((w * 3, h * 3), 0); im.paste(i, (x, y), i); x += w * 3 + 30
        y += h * 3 + 6
    im.crop((0, 0, 1900, y)).save(os.path.join(S.d, "test.png"))
