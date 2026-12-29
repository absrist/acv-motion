"""Naaleyinda (From Tomorrow): the whole video is one tear-off wall calendar. Each picture is a day of 2027, torn off at the cut.
python song_naaleyinda.py          -> naaleyinda (16:9) and naaleyinda-short (9:16)"""
import os, re, sys, json, itertools
from datetime import date as D
sys.path.insert(0, os.path.dirname(__file__))
from cal_kit import Cal, PAPER, RED, INK
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = 144.77; HERE = os.path.dirname(os.path.abspath(__file__))
N, I = "ನಾಳೆ", "ಇವತ್ತು"
def d(m, x): return D(2027, m, x)
# picture, start, date, label, layout, paper, rows of (word, time[, r = red])
S = [
 ("n01_hero", 0, d(1, 1), N, "L", "c", [[("ಈ ವರ್ಷ", 4.12)], [("ನಾನು", 4.75)], [("complete", 5.95, "r"), ("change", 6.48)], [("ಮಗಾ.", 6.92)]]),
 ("n35_shop", 8.3, d(1, 2), N, "F", "y", [[("ನಾಳೆಯಿಂದ", 8.45, "r")]]),
 ("n02_alarm", 13.5, d(1, 4), N, "R", "b", [[("ನಾಳೆಯಿಂದ", 18.95, "r")], [("gym-u,", 19.75)], [("ಬೆಳಿಗ್ಗೆ", 20.28), ("ಐದಕ್ಕೆ", 20.84)]]),
 ("n03_nine", 21.4, d(1, 5), N, "F", "c", [[("alarm", 21.4), ("ಐದಕ್ಕೆ,", 21.86)], [("ಕಣ್ಣು", 22.32), ("ಬಿಡೋದು", 22.68), ("ಒಂಬತ್ತಕ್ಕೆ", 23.1, "r")]]),
 ("n04_fee", 23.72, d(1, 11), N, "R", "p", [[("ಹೋದ್ ವರ್ಷ", 23.72)], [("ಕಟ್ಟಿದ್ದೆ", 24.18)], [("ಹನ್ನೆರಡು", 24.7, "r")], [("ತಿಂಗ್ಳ", 25.16), ("fees-u", 25.52)]]),
 ("n05_tread", 26.06, d(2, 9), N, "L", "m", [[("ಹೋಗಿದ್ದು", 26.06)], [("ಎರಡೇ ದಿನ,", 26.5, "r")], [("ಮಿಕ್ಕಿದ್ದೆಲ್ಲಾ", 27.2)], [("leaves-u", 28.02)]]),
 ("n06_leaf", 28.54, d(3, 1), N, "R", "w", [[("ನಾಳೆಯಿಂದ", 28.54, "r")], [("diet-u,", 29.28)], [("ಬರೀ", 29.72)], [("ಸೊಪ್ಪು ಕಾಳು", 30.28)]]),
 ("n07_holige", 31.02, d(4, 7), N, "L", "y", [[("ಅಮ್ಮ ಹೋಳಿಗೆ", 31.02)], [("ತಂದ್ಳು,", 31.75)], [("diet", 32.16), ("ಆಯ್ತು", 32.55)], [("ಹಾಳು", 32.85, "r")]]),
 ("n08_pot", 33.3, d(5, 3), N, "R", "p", [[("ನಾಳೆಯಿಂದ", 33.3, "r")], [("savings-u,", 34.06)], [("ಖರ್ಚಿಗೆ", 34.54)], [("full stop-u", 35.08)]]),
 ("n09_boxes", 35.82, d(5, 4), N, "F", "b", [[("ಅಷ್ಟರಲ್ಲಿ ಬಂತು", 35.82), ("sale-u,", 36.54, "r")], [("open ಆಯ್ತು", 36.86), ("ಆ app-u", 37.6)]]),
 ("n10_plan", 38.3, d(5, 30), N, "L", "c", [[("ಎಲ್ಲಾ", 38.3)], [("plan-u", 38.8)], [("ready ಇದೆ", 39.3, "r")]]),
 ("n11_sofa", 40.4, d(5, 31), N, "F", "m", [[("ಒಂದೇ ಒಂದು", 40.4), ("problem", 41.7, "r"), ("ಇದೆ...", 42.45)]]),
 ("n12_parade", 43.04, d(6, 6), N, "F", "y", [[("ನಾಳೆಯಿಂದ!", 43.04, "r"), ("ನಾಳೆಯಿಂದ!", 43.82, "r")], [("ಒಳ್ಳೆ", 44.98), ("ಹುಡ್ಗ", 45.6), ("ಆಗ್ತೀನಿ", 45.96), ("ನಾಳೆಯಿಂದ!", 46.8, "r")]]),
 ("n13_oath", 47.32, d(6, 14), N, "R", "p", [[("ಇವತ್ತೊಂದಿನ", 47.36)], [("ಬಿಟ್ಬಿಡು ಮಗಾ,", 48.48)], [("ಆಣೆ ಮಾಡ್ತೀನಿ", 49.62)], [("ನಿನ್ನಾಣೆಗಾ", 51.16, "r")]]),
 ("n14_rain", 52.08, d(6, 21), N, "F", "w", [[("ನಾಳೆಯಿಂದ!", 52.1, "r"), ("ನಾಳೆಯಿಂದ!", 53.0, "r")]]),
 ("n37_monsoon", 57.0, d(7, 12), N, "Q", "b", []),
 ("n15_book", 61.95, d(8, 2), N, "R", "m", [[("ನಾಳೆಯಿಂದ", 61.98, "r")], [("phone ಇಲ್ಲ,", 62.86)], [("ಪುಸ್ತಕ", 63.38)], [("ಹಿಡೀತೀನಿ", 63.82)]]),
 ("n16_photo", 64.42, d(8, 3), N, "F", "c", [[("ಮೊದಲ page-ನ", 64.42), ("photo", 65.1, "r"), ("ತೆಗ್ದು", 65.54)], [("story", 65.82), ("ಹಾಕ್ತೀನಿ", 66.22)]]),
 ("n17_dabba", 66.96, d(8, 23), N, "L", "p", [[("ನಾಳೆಯಿಂದ", 66.96, "r")], [("ಅವಳಿಗೆ", 67.66)], [("message-ಏ", 68.2)], [("ಮಾಡಲ್ಲ", 68.65)]]),
 ("n18_leap", 69.2, d(8, 24), N, "F", "y", [[("ಅವಳೇ", 69.2), ("“hi”", 69.58, "r"), ("ಅಂದ್ರೆ ಮಾತ್ರ...", 69.84)], [("ಅದು", 70.43), ("ಲೆಕ್ಕಕ್ಕಿಲ್ಲ", 70.76)]]),
 ("n19_door", 71.66, d(9, 13), N, "R", "c", [[("ನಾಳೆಯಿಂದ", 71.68, "r")], [("ಅಪ್ಪನ್ ಜೊತೆ", 72.48)], [("ಕೂತು", 73.12)], [("ಮಾತಾಡ್ಬೇಕು", 73.45)]]),
 ("n20_eat", 74.2, d(9, 14), N, "L", "w", [[("ಬರೀ", 74.2)], [("“ಊಟ ಆಯ್ತಾ”", 74.6, "r")], [("ಅಲ್ಲ, ಪೂರ್ತಿ", 75.24)], [("ಕೇಳ್ಬೇಕು", 75.85)]]),
 ("n22_auto", 76.68, d(10, 4), N, "R", "m", [[("ಎಲ್ಲಾ plan-u", 76.7)], [("ready ಇದೆ,", 77.75)], [("ಒಂದೇ ಒಂದು", 78.78)], [("problem ಇದೆ...", 80.1, "r")]]),
 ("n23_yoga", 81.42, d(10, 10), N, "L", "y", [[("ನಾಳೆಯಿಂದ!", 81.42, "r")], [("ನಾಳೆಯಿಂದ!", 82.2, "r")], [("ಒಳ್ಳೆ", 83.36), ("ಹುಡ್ಗ", 83.98)], [("ಆಗ್ತೀನಿ", 84.34)], [("ನಾಳೆಯಿಂದ!", 85.18, "r")]]),
 ("n24_dosa", 85.7, d(10, 18), N, "R", "p", [[("ಇವತ್ತೊಂದಿನ", 85.74)], [("ಬಿಟ್ಬಿಡು ಮಗಾ,", 86.86)], [("ಆಣೆ ಮಾಡ್ತೀನಿ", 88.0)], [("ನಿನ್ನಾಣೆಗಾ", 89.54, "r")]]),
 ("n36_diwali", 90.46, d(10, 29), N, "F", "b", [[("ನಾಳೆಯಿಂದ!", 90.48, "r"), ("ನಾಳೆಯಿಂದ!", 91.4, "r")]]),
 ("n21_pages", 95.6, d(12, 5), N, "R", "c", [[("ನಾಳೆಯಿಂದ!", 99.62, "r")]]),
 ("n38_yearend", 101.0, d(12, 27), N, "Q", "w", []),
 ("n25_window", 104.35, d(12, 28), N, "Q", "w", [[("ಅಪ್ಪಂಗೆ ಹೇಳ್ದೆ,", 105.7)], [("“ನಾಳೆ ಬರ್ತೀನಿ ಊರಿಗೆ”", 106.46)]]),
 ("n26_appa", 107.9, d(12, 28), N, "Q", "w", [[("ಅಪ್ಪ ನಕ್ಕು ಅಂದ್ರು,", 107.95)], [("“ನಾಳೆ", 108.88), ("ಗೊತ್ತು", 109.12), ("ಯಾರಿಗೆ?”", 109.62, "r")]]),
 ("n27_phone", 110.26, d(12, 28), N, "Q", "w", [[("phone ಇಟ್ಟು", 110.28)], [("ಒಂದ್ ನಿಮಿಷ", 110.96), ("ಸುಮ್ನೆ ಕೂತೆ", 111.6)]]),
 ("n28_bus", 112.75, d(12, 28), I, "Q", "w", [[("bus ಹತ್ತಿದೆ.", 112.8)], [("ಇವತ್ತೇ.", 113.94, "r")]]),
 ("n29_gate", 115.15, d(12, 29), I, "L", "y", [[("ಇವತ್ತಿಂದ!", 115.2, "r")], [("ಇವತ್ತಿಂದ!", 116.0, "r")], [("ಅಪ್ಪನ್ ಜೊತೆ", 117.0)], [("coffee", 118.1), ]]),
 ("n30_sugar", 119.5, d(12, 29), I, "R", "c", [[("ಸಕ್ರೆ ಜಾಸ್ತಿ", 119.5)], [("ಹಾಕ್ದೆ,", 120.2)], [("ಬೈದ್ರು", 120.94, "r"), ("ಮಗಾ", 121.5)]]),
 ("n31_steps", 122.04, d(12, 30), I, "L", "m", [[("ಆ ಬೈಗುಳಾನೂ", 122.04)], [("sweet-ಏ", 122.94, "r")], [("ಗುರು ಈಗ", 123.46)]]),
 ("n32_amma", 124.5, d(12, 30), I, "F", "p", [[("ಇವತ್ತಿಂದ!", 124.52, "r"), ("ಇವತ್ತಿಂದ!", 125.4, "r")]]),
 ("n33_yard", 128.2, d(12, 31), I, "F", "y", [[("ಇವತ್ತಿಂದ!", 128.3, "r"), ("ಇವತ್ತಿಂದ!", 129.6, "r")]]),
 ("n34_shoe", 133.4, d(12, 31), I, "L", "b", [[("gym-u", 134.1)], [("ಮಾತ್ರ...", 134.5)], [("ನಾಳೆಯಿಂದ.", 136.2, "r")]]),
 ("n39_cots", 138.6, D(2028, 1, 1), N, "Q", "w", [[("gym-u ಮಾತ್ರ...", 139.3)], [("ನಾಳೆಯಿಂದ.", 142.2, "r")]]),
]
PLACE = {}
f = os.path.join(K, "naaleyinda", "place.json")
if os.path.exists(f): PLACE = json.load(open(f, encoding="utf-8"))


WID = os.path.join(HERE, "widths.json")
W_ = json.load(open(WID, encoding="utf-8")) if os.path.exists(WID) else {}


def measure(texts):
    """real width of each row (Noto Sans Kannada 900, 88% wide) in em, measured once by Chrome and kept in widths.json"""
    new = [t for t in dict.fromkeys(texts) if t not in W_]
    if not new: return
    import subprocess, html, glob
    exe = glob.glob(os.path.expanduser("~/.cache/hyperframes/chrome/**/chrome-headless-shell.exe"), recursive=True)[0]
    f = os.path.join(HERE, "_measure.html"); font = os.path.join(K, "naaleyinda", "assets", "fonts", "NotoSansKannada.ttf").replace("\\", "/")
    open(f, "w", encoding="utf-8").write('<meta charset=utf-8><style>@font-face{font-family:NK;src:url("file:///' + font + '");font-weight:100 900;font-stretch:62.5% 100%}span{font:900 100px NK;font-stretch:88%;white-space:pre}</style>'
        + "".join(f"<div><span>{html.escape(t)}</span></div>" for t in new) + "<script>document.fonts.load('900 100px NK').then(()=>{document.title='['+[...document.querySelectorAll('span')].map(x=>(x.getBoundingClientRect().width/100).toFixed(3))+']'})</script>")
    o = subprocess.run([exe, "--headless", "--disable-gpu", "--allow-file-access-from-files",
        "--virtual-time-budget=4000", "--dump-dom", "file:///" + f.replace("\\", "/")], capture_output=True, timeout=60).stdout.decode("utf-8")
    v = json.loads(re.search(r"<title>(\[.*?\])</title>", o).group(1)); W_.update(zip(new, v)); json.dump(W_, open(WID, "w", encoding="utf-8"), ensure_ascii=False)


def fit(rows, w, h, cap):
    if not rows: return cap
    t = [" ".join(q[0] for q in r) for r in rows]; measure(t); m = max(W_[x] for x in t) * 1.01
    return int(min(cap, w / m, h / (1.17 * len(rows))))


def land(p, n, im, a, b, dt, tag, lay, pap, rows, o, last):
    W, H, T = 1920, 1080, p.BAR; red = RED if pap != "r" else "#ffd400"
    dc = RED if dt.weekday() == 6 or (dt.month, dt.day) in ((1, 1), (4, 7), (10, 29)) else INK
    bg = f"background:{PAPER[pap]};"; pos = o.get("pos", "50% 40%"); cam = o.get("cam", (1, 1.06, 50, 45, 0, 0) if n % 2 else (1.06, 1, 50, 45, 0, 0))
    tc = INK if tag == N else "#157a3c"
    if lay in "LR":  # paper column beside the picture
        w = 650; x = 0 if lay == "L" else W - w; s = fit(rows, w - 110, 420, 112)
        ph = (w if lay == "L" else 0, 0, W - w, H); edge = f"left:{w - 9 if lay == 'L' else x}px;top:0;width:9px;height:{H}px;background:{RED}"
        inner = (f'<div class="pn" style="{bg}left:{x}px;top:0;width:{w}px;height:{H}px"></div><div class="pn" style="{edge}"></div>' + p.date(dt, tag, x + 55, 112, w - 110, 300, dc, 46, tc)
                 + p.ly(rows, x + 55, H - 70 - int(s * 1.17 * len(rows)), s, INK, red))
    elif lay == "F":  # full picture, a paper strip at the foot, the date as a small tab
        s = fit(rows, 1330, 210, 104); h = int(s * 1.17 * max(len(rows), 1)) + 62; y = H - h; ph = (0, 0, W, H); dx = o.get("dx", 60)
        inner = (f'<div class="pn" style="{bg}left:0;top:{y}px;width:{W}px;height:{h}px;border-top:9px solid {RED};box-sizing:border-box"></div>'
                 f'<div class="pn" style="{bg}left:{dx}px;top:{H - 400}px;width:360px;height:420px;border:9px solid {RED};box-sizing:border-box"></div>'
                 + p.date(dt, tag, dx + 38, H - 362, 284, 178, dc, 34, tc, True) + p.ly(rows, dx + 420, y + 40, s, INK, red))
        if dx > 900: inner = inner.replace(f"left:{dx + 420}px", "left:80px")
    else:  # quiet: only the picture, white words, a small date
        s = fit(rows, 1500, 230, 92); ph = (0, 0, W, H); y = o.get("y", H - 90 - int(s * 1.17 * len(rows)))
        inner = (f'<div style="position:absolute;inset:0;background:linear-gradient(0deg,#000b,#0000 42%)"></div><div class="pn" style="{bg}left:{o.get("dx", 1555)}px;top:44px;width:300px;height:300px"></div>'
                 + p.date(dt, tag, o.get("dx", 1555) + 26, 84, 248, 124, dc, 27, tc, True) + p.ly(rows, 90, y, s, "#fff", "#ffd400"))
    p.page(im, a, b, inner, ph, cam=cam, pos=pos, first=n == 0, last=last, side=1 if n % 2 else -1, tear=.46)


def wrap(rows, w, h, cap, most=5):
    """break long rows further (never join two), so the words are as big as the paper allows"""
    def ways(r):
        ws = [(t, q[1] + i * .12, *q[2:]) for q in r for i, t in enumerate(q[0].split(" "))]
        for n in range(1, len(ws) + 1):
            for cut in itertools.combinations(range(1, len(ws)), n - 1):
                c = (0, *cut, len(ws)); yield [ws[a:b] for a, b in zip(c, c[1:])]
    best = None
    for combo in itertools.product(*(list(ways(r)) for r in rows)):
        R = [l for part in combo for l in part]; n = len(R)
        if not R or n > most: continue
        m = max(sum(EST(q[0]) for q in r) + .24 * (len(r) - 1) for r in R); k = min(cap, w / m, h / (1.17 * n)) - n * 1.5
        if best is None or k > best[0]: best = (k, R)
    if best is None: return rows, fit(rows, w, h, cap)
    return best[1], fit(best[1], w, h, cap)
def EST(t): return W_.get(t) or (measure([t]) or W_[t])


def port(p, n, im, a, b, dt, tag, lay, pap, rows, o, last, first):
    W, H = 1080, 1920; red = RED; dc = RED if dt.weekday() == 6 or (dt.month, dt.day) == (4, 7) else INK; bg = f"background:{PAPER[pap]};"; tc = INK
    rows = o.get("srows", rows); pos = o.get("spos", "50% 40%"); cam = o.get("scam", (1, 1.07, 50, 45, 0, 0) if n % 2 else (1.07, 1, 50, 45, 0, 0))
    measure([t for r in rows for q in r for t in q[0].split(" ")]); rows, s = wrap(rows, 555, 540, 150); up = n % 2 == 0; ph_h = 1010
    y = 0 if up else ph_h; h = H - ph_h; ph = (0, h if up else 0, W, ph_h); e = h - 9 if up else y
    if up: dy, ly = 250, 250
    else: dy, ly = y + 80, y + 70
    inner = (f'<div class="pn" style="{bg}left:0;top:{y}px;width:{W}px;height:{h}px"></div><div class="pn" style="left:0;top:{e}px;width:{W}px;height:9px;background:{RED}"></div>'
             + p.date(dt, tag, 60, dy, 360, 250, dc, 40, tc, True) + p.ly(rows, 470, ly, s, INK, red))
    p.page(im, a, b, inner, ph, cam=cam, pos=pos, first=first, last=last, side=1 if n % 2 else -1, tear=.42)


def build(short=False):
    name = "naaleyinda-short" if short else "naaleyinda"; A, B = (18.62, 54.3) if short else (0, END)
    p = Cal(name, 1080 if short else 1920, 1920 if short else 1080, round(B - A, 3), t0=A, bg="#2a0b0e", title="ನಾಳೆಯಿಂದ | Naaleyinda")
    p.BAR = 60 if short else 44; F = os.path.join(K, name, "assets", "img"); miss = []
    L = [(x, S[i + 1][1] if i + 1 < len(S) else END) for i, x in enumerate(S)]
    if short: L = [q for q in L if q[1] > A + .3 and q[0][1] < B - .3]
    for n, ((im, a, dt, tag, lay, pap, rows), b) in enumerate(L):
        o = PLACE.get(im, {}); last = n == len(L) - 1; a0 = max(a - (.1 if n else 0), A); b0 = B if last else b - .1; src = im + ".jpg"
        if not os.path.exists(os.path.join(F, src)): miss.append(im)
        (port(p, n, src, a0, b0, dt, tag, lay, pap, rows, o, last, n == 0) if short else land(p, n, src, a0, b0, dt, tag, o.get("lay", lay), pap, rows, o, last))
    p.binding(); p.write(os.path.join(K, name)); print(name, p.dur, "missing", miss)


if __name__ == "__main__": build(); build(True)
