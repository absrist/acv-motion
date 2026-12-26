"""ನೆಂಚ್ಕೊಳ್ಳೋಕೆ ಏನಿದೆ? | Nenchkollakke Enide: one table from 8 PM to 1 AM, only seen from straight above.
Words = round paper coasters that drop on the table. Gani's hand grabs a picture and drags it off the table."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = """@font-face{font-family:AT;src:url("assets/fonts/Anton.ttf")}
.co{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;text-align:center;font-family:AT,AK;font-weight:800;font-stretch:78%;line-height:1.12;white-space:nowrap;
 background:radial-gradient(circle at 35% 28%,#fbf1dc,#ecdcba 62%,#d9c397);color:#2a170c;box-shadow:0 10px 18px #000a,0 2px 3px #000b,inset 0 0 0 2px #fff6}
.co:before{content:"";position:absolute;inset:5.5%;border-radius:50%;border:4px solid currentColor;opacity:.75}
.co:after{content:"";position:absolute;inset:8.5%;border-radius:50%;border:1.5px dashed currentColor;opacity:.55}
.co.g{background:radial-gradient(circle at 35% 28%,#2f6b4a,#1c4a31 62%,#123422);color:#fbeecb}
.co.y{background:radial-gradient(circle at 35% 28%,#ffce54,#f0ab22 62%,#cf8a10);color:#3b1604}
.co.r{background:radial-gradient(circle at 35% 28%,#ec4a37,#c5201b 62%,#971211);color:#fff3dc}
.co b{position:relative;font-weight:800;padding-top:.06em}
.hand{position:absolute;filter:drop-shadow(0 26px 22px #000b)}
.bl{position:absolute;font-family:AK;font-stretch:80%;color:#2b2b33}
.fade{position:absolute;inset:0;background:#000}"""
D = 200.4
CUT = dict(bang=(0, 3.45), kitchen=(3.45, 9.3), tray=(9.3, 14.4), arrive8=(14.4, 19.9), onion=(19.9, 24.6), five=(24.6, 28.9), glasses=(28.9, 33.05), water=(33.05, 37.75),
 kabab=(37.75, 42.35), peanuts=(42.35, 46.6), sixtyfive=(46.6, 52.2), cheers=(52.2, 56.1), nothing=(56.1, 60.75), beg=(60.75, 65.2), pickle=(65.2, 69.7), halves=(69.7, 73.95), spin=(73.95, 78.3),
 circle=(78.3, 82.6), plates=(82.6, 87.2), conga=(87.2, 91.7), neighbour=(91.7, 96.85), bill=(96.85, 101.45), cash=(101.45, 106.05), handi=(106.05, 110.45), pie=(110.45, 115.05), waiter2=(115.05, 119.65),
 gheerice=(119.65, 124.95), fort=(124.95, 129.1), pjar=(129.1, 133.45), stack=(133.45, 137.65), chase=(137.65, 144.0), closing=(144.0, 152.05), key=(152.05, 156.1), street=(156.1, 157.2), car2=(157.2, 161.2),
 door1=(161.2, 163.0), door2=(163.0, 164.85), amma=(164.85, 169.45), feast=(169.45, 174.3), longtable=(174.3, 176.8), terrace=(176.8, 184.2), icecream=(184.2, 192.6), wood=(192.6, D))
LAT = re.compile(r"[A-Za-z0-9 ,.'-]")


WJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nench_w.json"); WD = json.load(open(WJ, encoding="utf-8")) if os.path.exists(WJ) else {}


def wid(txt, size):
    """real width of the widest line (measured once in the browser, see nench_w.json)"""
    return max(WD.get(l, 1.0 * len(l)) for l in txt.split("|")) * size


def dia(txt, size):
    n = txt.count("|") + 1; w = wid(txt, size)
    return max(((w * w + (n * size * 1.0) ** 2) ** .5) * 1.12 + 26, size * 2.35)


def coaster(p, txt, t, end, cx, cy, size=64, col="", d=None, z=20, W=1920, drop=True):
    d = d or dia(txt, size)
    a = max(t - .1, p.t0); v = p.vis(a, end)
    if not v: return d
    i = p.uid("co"); rot = [-7, 5, -3, 8, -5, 3][p.n % 6]
    p.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{10 + p.n % 9}" style="left:{cx - d / 2:.0f}px;top:{cy - d / 2:.0f}px;width:{d:.0f}px;height:{d:.0f}px;z-index:{z};overflow:visible">'
                  f'<div class="in"><div class="co {col}" style="inset:0;font-size:{size}px"><b>{txt.replace("|", "<br>")}</b></div></div></div>')
    if drop and t > p.t0 + .05:
        p.tw(f"#{i} .co", {"opacity": 0, "scale": 1.55, "rotation": rot * 3.5}, {"opacity": 1, "scale": 1, "rotation": rot}, t - .1, .17, "power2.in")
    else:
        p.js.append(f'tl.set("#{i} .co",{{rotation:{rot}}},0);')
    return d


def line(p, words, end, x, y, size=64, gap=-14, W=1920, z=20, jit=16):
    """coasters side by side, left edge x, centre line y; words: (text, time, colour)"""
    for n, w in enumerate(words):
        d = dia(w[0], size)
        coaster(p, w[0], w[1], end, x + d / 2, y + (jit if n % 2 else -jit), size, w[2] if len(w) > 2 else "", d, z + n)
        x += d + gap


PULL = .34


def hand(p, t, y=430, w=1000, W=1920, x=None):
    """the arm comes in from the right, grips at t, leaves with the picture"""
    h = w * 640 / 1100; v = p.vis(t - .42, t + PULL + .08)
    if not v: return
    i = p.uid("h"); x = W - w if x is None else x
    p.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="22" style="left:0;top:0;width:{W}px;height:{p.H}px;z-index:40"><div class="in"><img class="hand" src="assets/img/hand.png" style="left:{x}px;top:{y}px;width:{w + 40}px"></div></div>')
    p.js.append(f'tl.fromTo("#{i} .in",{{x:{w + 60},rotation:4}},{{x:0,rotation:0,duration:.3,ease:"power2.out"}},{max(t - .42 - p.t0, 0):.3f}).to("#{i} .in",{{x:{W * 1.02:.0f},duration:{PULL},ease:"power2.in"}},{t - p.t0:.3f});')


def drag(p, i, t, W=1920):
    """outgoing picture i: shrinks a little so its edge shows, then leaves with the hand"""
    p.js.append(f'tl.fromTo("#{i}",{{scale:1,transformOrigin:"20% 50%"}},{{scale:.86,duration:.26,ease:"power2.inOut"}},{t - .3 - p.t0:.3f}).to("#{i}",{{x:{W * 1.02:.0f},rotation:3,duration:{PULL},ease:"power2.in"}},{t - p.t0:.3f});')


TURN = lambda deg, s=1.5, d=.5: ({"rotation": deg, "scale": s}, {"rotation": 0, "scale": 1}, d, "power3.out")


# (words, end of the row, x, y, size) ; every word has its own coaster
def ROWS():
    g, y, r = "g", "y", "r"; C = CUT; e = lambda n: C[n][1]
    return [
     ("kitchen", [("ಅಣ್ಣಾ!", 7.14, r)], 1470, 900, 92),
     ("tray", [("ನೆಂಚ್|ಕೊಳ್ಳೋಕೆ", 9.84, g), ("ಏನಿದೆ?", 10.68, y)], 60, 850, 76),
     ("five", [("ಐದು", 24.93, y), ("ಜನ,", 25.75), ("ಒಂದೇ", 26.6), ("table-u", 27.66, g)], 40, 900, 64),
     ("glasses", [("ನಾಲ್ಕು", 29.18, y), ("glass-u,", 30.13), ("ಒಂದು", 31.05, y), ("ನೀರ್|bottle-u", 32.11, g)], 40, 900, 64),
     ("water", [("ಗಣಿ", 33.1, r), ("ಕುಡಿಯಲ್ಲ,", 33.99), ("ಒಳ್ಳೆ", 35.42), ("ಹುಡ್ಗ", 36.26, g), ("ಪಾಪ", 37.23)], 40, 900, 62),
     ("kabab", [("kabab", 37.94, r), ("ಬಂದ್ರೆ", 39.55), ("ಮಾತ್ರ", 40.17), ("ಅವ್ನೇ", 40.75), ("ನಮ್ಗೆ", 41.4), ("ಶಾಪ", 41.92, g)], 40, 910, 60),
     ("peanuts", [("ಮಸಾಲೆ|ಕಡ್ಲೆ", 42.72, y), ("ಈಗ|ತಾನೆ", 44.65), ("ಬಂದಿತ್ತು", 45.6, g)], 40, 890, 64),
     ("sixtyfive", [("chicken", 46.75, r), ("sixty-|five-u...", 48.4), ("five-ಏ", 49.82, y), ("ಆಗೋಯ್ತು!", 50.4, r)], 40, 890, 64),
     ("cheers", [("ನಾವು", 52.51), ("cheers", 53.0, y), ("ಅಂತ", 53.45), ("glass", 53.81), ("ಎತ್ತೋಷ್ಟ್ರಲ್ಲಿ", 54.37, g)], 40, 900, 58),
     ("nothing", [("plate-ಏ", 56.3, y), ("ತೊಳ್ದಂಗಿದೆ", 57.13, r), ("ನಮ್", 58.79), ("table-|ಅಲ್ಲಿ!", 59.46, g)], 40, 900, 62),
     ("beg", [("ನೆಂಚ್|ಕೊಳ್ಳೋಕೆ", 61.1, g), ("ಏನಿದೆ?", 62.84, y)], 40, 870, 72),
     ("pickle", [("ಉಪ್ಪಿನ|ಕಾಯಿ", 65.75, g), ("ಆದ್ರೂ?", 67.3, y)], 40, 870, 72),
     ("halves", [("ಕುಡಿಯೋರು", 70.2), ("ನಾವು,", 71.5), ("ತಿನ್ನೋನು", 72.06, y), ("ಅವ್ನು", 73.51, r)], 40, 890, 62),
     ("spin", [("ಗಣೀ!", 74.37, r), ("ಗಣೀ!", 75.6, r), ("ನಮ್ಗೂ", 76.35), ("ಒಂದ್|piece", 77.05, y), ("ಇಡೋ!", 77.87, g)], 40, 900, 62),
     ("bill", [("bill-u", 97.31, r), ("ಬಂತು,", 98.68), ("ಐದು", 99.07, y), ("ಭಾಗ", 100.25), ("ಮಾಡಿ", 100.8)], 40, 900, 62),
     ("cash", [("ಗಣಿ|ಅಂದ,", 101.5, r), ("ನಾನ್", 103.61), ("ಕುಡ್ದೇ", 104.19, y), ("ಇಲ್ಲ", 104.74, r), ("ನೋಡಿ", 105.33)], 40, 900, 62),
     ("handi", [("ಎಣ್ಣೆಗಿಂತ", 106.1), ("sides-ಏ", 107.77, y), ("ಜಾಸ್ತಿ", 108.6, r), ("ಕಾಸು", 109.69, g)], 40, 890, 62),
     ("pie", [("ಅದ್ರಲ್ಲಿ", 110.5), ("ಮುಕ್ಕಾಲು", 111.97, r), ("ಇವ್ನದೇ", 113.09, y), ("case-u", 114.39)], 40, 900, 62),
     ("waiter2", [("waiter-u|ಬಂದ,", 115.4), ("last|order", 117.2, y), ("ಸಾರ್?", 119.2, g)], 40, 890, 62),
     ("gheerice", [("ಗಣಿ|ಅಂದ,", 119.7, r), ("ghee|rice-u,", 121.32, y), ("ಜೊತೆಗೆ", 122.32), ("ಒಂದು", 123.16), ("ಸಾರ್!", 123.99, g)], 40, 900, 62),
     ("fort", [("ನೆಂಚ್|ಕೊಳ್ಳೋಕೆ", 125.23, g), ("ಏನಿದೆ?", 126.24, y)], 40, 870, 72),
     ("pjar", [("ಉಪ್ಪಿನ|ಕಾಯಿ", 129.23, g), ("ಆದ್ರೂ?", 130.52, y)], 40, 575, 72),
     ("stack", [("ಕುಡಿಯೋರು", 133.6), ("ನಾವು,", 134.9), ("ತಿನ್ನೋನು", 135.6, y), ("ಅವ್ನು", 136.92, r)], 40, 890, 62),
     ("chase", [("ಗಣೀ!", 137.87, r), ("ಗಣೀ!", 139.05, r), ("ನಮ್ಗೂ", 139.75), ("ಒಂದ್|piece", 140.4, y), ("ಇಡೋ!", 141.2, g)], 40, 900, 62),
     ("key", [("ರಾತ್ರಿ", 152.3), ("ಒಂದು", 152.95), ("ಗಂಟೆ,", 153.43, y), ("key", 153.99, r), ("ಅವ್ನ", 155.11), ("ಕೈಲಿ", 155.72, g)], 40, 910, 58),
     ("car2", [("ನಾವೆಲ್ಲಾ", 157.3), ("ಗೊರಕೆ", 158.22, y), ("ಅವನ್", 158.9), ("ಗಾಡೀಲಿ", 159.62, g)], 900, 560, 62),
     ("door1", [("ಒಬ್ಬೊಬ್ರನ್ನೂ", 161.64)], 40, 890, 62),
     ("door2", [("ಮನೆ|ಬಾಗ್ಲಿಗೇ", 163.15, y), ("ಬಿಟ್ಟ", 164.2, g)], 40, 890, 62),
     ("amma", [("ಅಮ್ಮಂಗ್", 164.95), ("ಹೇಳಲ್ಲ", 165.86, r), ("ಹೋಗೋ", 166.41, y), ("ಅಂತ", 167.6), ("ನಕ್ಬಿಟ್ಟ", 168.5, g)], 40, 900, 60),
     ("feast", [("ಗಣಿಗೇ", 169.54, r), ("ಕೊಡ್ರೋ!", 170.12, y), ("ಎಲ್ಲಾ", 170.8), ("ಕೊಡ್ರೋ!", 171.4, y)], 40, 900, 62),
     ("leg", [("ಇನ್ನೊಂದ್", 172.07), ("leg|piece-u!", 172.8, r), ("ಅವ್ನಿಗೇ", 173.35), ("ಇಡ್ರೋ!", 173.98, g)], 40, 900, 62),
     ("longtable", [("ಕುಡಿಯೋರು", 174.37), ("ನಾವು,", 175.08), ("ಕಾಯೋನು", 175.6, y), ("ಅವ್ನು", 176.26, r)], 40, 890, 62),
     ("terrace", [("ಗಣೀ!", 176.9, r), ("ಗಣೀ!", 177.67, r), ("ಹೊಟ್ಟೆ", 178.2), ("ತುಂಬಾ", 178.89, y), ("ತಿನ್ನೋ!", 179.46, g)], 40, 900, 62),
     ("icecream", [("ಲೋ...", 188.95), ("ice cream", 189.64, y), ("ಹೇಳ್ಲಾ?", 190.35, g)], 40, 890, 72)]

CAM = dict(bill=(1, 1, 50, 50, 0, 0), bang=(1.18, 1.0, 50, 50, 0, 0), kitchen=(1.0, 1.1, 40, 45, 0, 0), tray=(1.0, 1.1, 60, 40, 0, 0), five=(1.12, 1.0, 50, 50, 0, 0), water=(1.0, 1.08, 50, 50, 0, 0), nothing=(1.0, 1.1, 50, 60, 0, 0),
           spin=(1.0, 1.12, 50, 50, 0, 0), circle=(1.12, 1.0, 50, 50, 0, 0), key=(1.0, 1.12, 48, 60, 0, 0), icecream=(1.0, 1.08, 50, 50, 0, 0))
# pictures that Gani's hand drags away, height of his hand; pictures that come in turning like a plate
DRAG = dict(kitchen=430, five=330, kabab=430, nothing=300, halves=430, neighbour=380, cash=560, fort=430, stack=420, longtable=430)
SPINS = dict(kitchen=-24, plates=30, onion=22, peanuts=-20, pickle=26, spin=-60, circle=70, conga=-26, handi=24, pjar=-24, chase=30, feast=-60, icecream=20)
SH = '<div class="sh" style="position:absolute;inset:0;background:linear-gradient(0deg,#000b,#0005 22%,transparent 40%)"></div>'


def bill_text(p):
    rows = [("ಕಬಾಬ್", "× 6"), ("ಚಿಕನ್ 65", "× 4"), ("ಮಸಾಲೆ ಕಡ್ಲೆ", "× 9"), ("ಮೊಟ್ಟೆ ಬುರ್ಜಿ", "× 5"), ("ಘೀ ರೈಸ್", "× 3"), ("ಪರೋಟ", "× 12"), ("ಈರುಳ್ಳಿ", "× 14"), ("ಉಪ್ಪಿನಕಾಯಿ", "× 8"), ("ನೀರ್ ಬಾಟ್ಲು", "× 1")]
    return "".join(f'<div style="position:absolute;left:818px;top:{34 + k * 88}px;width:262px;display:flex;justify-content:space-between;font:600 34px/1.3 AK;font-stretch:78%;color:#26262e;opacity:.88"><span>{a}</span><span>{b}</span></div>' for k, (a, b) in enumerate(rows))


def full():
    p = Page("nench", 1920, 1080, D, css=CSS, bg="#1c0f0a", title="ನೆಂಚ್ಕೊಳ್ಳೋಕೆ ಏನಿದೆ? | Nenchkollakke Enide")
    F = os.path.join(K, "nench", "assets", "img"); miss = []; ids = {}
    names = list(CUT)
    for n, k in enumerate(names):
        a, b = CUT[k]
        if not os.path.exists(os.path.join(F, k + ".jpg")): miss.append(k); continue
        dragged = n > 0 and names[n - 1] in DRAG and names[n - 1] in ids
        end = b + PULL if k in DRAG else b
        cam = CAM.get(k, (1.0, 1.08, 50, 50, 0, 0) if n % 2 else (1.08, 1.0, 50, 50, 0, 0))
        has = any(r[0] == k for r in ROWS())
        ids[k] = p.shot(k + ".jpg", a, end, cam=cam, extra=(SH if has else ""), z=10 if k in DRAG else 1, track=1 + n % 2,
                        tin=TURN(SPINS[k]) if k in SPINS and not dragged else None)
        if k in DRAG: hand(p, b, y=DRAG[k]); drag(p, ids[k], b)
    # the hook on the first picture: both words slam with the bangs
    for w in (("ನೆಂಚ್|ಕೊಳ್ಳೋಕೆ", .18, "g", 640, 400, 104), ("ಏನಿದೆ?", 1.16, "y", 1290, 640, 150)):
        coaster(p, w[0], w[1], CUT["bang"][1], w[3], w[4], w[5], w[2])
    for k, ws, x, y, sz in ROWS():
        host = "feast" if k == "leg" else k
        if host not in ids: continue
        t1 = 171.95 if k == "feast" else CUT[host][1]
        if host in DRAG: t1 -= .3
        sz *= 1.22  # keep the row inside the frame
        tot = sum(dia(w[0], sz) - 14 for w in ws)
        if tot > 1800: sz = sz * 1800 / tot * .97
        mx = max(dia(w[0], sz) for w in ws); line(p, ws, t1, x, min(y, 1080 - mx / 2 - 34), sz)
    big = lambda t0, w1, w2, t1, end, cx, cy: (coaster(p, w1, t0, end, cx, cy, 92, "r", z=30), coaster(p, w2, t1, end, cx + 268, cy + 60, 92, "r", z=31))
    big(63.44, "ಏನೂ", "ಇಲ್ಲ!", 63.9, 64.85, 1330, 860); big(68.14, "ಅದೂ", "ಇಲ್ಲ!", 68.7, 69.6, 1330, 860)
    big(126.99, "ಏನೂ", "ಇಲ್ಲ!", 127.57, 128.8, 1330, 860); big(131.4, "ಅದೂ", "ಇಲ್ಲ!", 132.07, 133.4, 960, 870)
    # the drop: question and answer fly to the four corners
    for t0, k, wd, col, cx, cy in ((79.03, "circle", "ಏನಿದೆ?", "y", 230, 210), (80.4, "circle", "ಏನಿದೆ?", "y", 1690, 210), (81.12, "circle", "ಏನೂ|ಇಲ್ಲ!", "r", 960, 880),
                                  (82.75, "plates", "ಏನಿದೆ?", "y", 230, 210), (83.65, "plates", "ಅದೂ|ಇಲ್ಲ!", "r", 1690, 210), (84.96, "plates", "ಏನಿದೆ?", "y", 230, 870), (85.66, "plates", "ಏನಿದೆ?", "y", 1690, 870), (87.6, "conga", "ಏನಿದೆ?", "y", 560, 890), (88.05, "conga", "ಅದೂ|ಇಲ್ಲ!", "r", 960, 910)):
        if k in ids: coaster(p, wd, t0, CUT[k][1], cx, cy, 84, col, z=30)
    if "bill" in ids:
        a, b = CUT["bill"]
        p.layer(bill_text(p), a, b, (0, 0, 1920, 1080), z=3, track=4)
    # last picture: an empty table, one coaster per word of the title, then his hand takes the last one
    a = CUT["wood"][0]
    if "wood" in ids:
        coaster(p, "ನೆಂಚ್|ಕೊಳ್ಳೋಕೆ", a + .9, D, 700, 500, 118, "g", z=20); coaster(p, "ಏನಿದೆ?", a + 1.5, D, 1330, 610, 130, "y", z=21)
    i = p.uid("l"); p.html.append(f'<div class="clip layer" id="{i}" data-start="199.3" data-duration="{D - 199.3:.2f}" data-track-index="24" style="inset:0;z-index:60"><div class="in fade"></div></div>')
    p.tw(f"#{i} .in", {"opacity": 0}, {"opacity": 1}, 199.35, .95, "power1.in")
    p.write(os.path.join(K, "nench")); print("missing", miss)


SC = [("v_sixty", 46.6, 52.2, "sixtyfive"), ("v_cheers", 52.2, 56.1, "cheers"), ("v_nothing", 56.1, 60.75, "nothing"), ("v_beg", 60.75, 65.2, "beg"), ("v_pickle", 65.2, 69.7, "pickle"), ("v_five", 69.7, 73.95, "halves"), ("v_dance", 73.95, 82.6, "spin")]


def wrap(p, ws, end, size, cy, W=1080, mx=960):
    """coasters in centred lines around height cy"""
    rows = [[]]
    for w in ws:
        dd = dia(w[0], size)
        if rows[-1] and sum(q[1] - 14 for q in rows[-1]) + dd > mx: rows.append([])
        rows[-1].append((w, dd))
    hs = [max(q[1] for q in r) for r in rows]; y = cy - (sum(hs) - 16 * (len(hs) - 1)) / 2
    for r, h in zip(rows, hs):
        x = (W - sum(q[1] for q in r) + 14 * (len(r) - 1)) / 2
        for n, (w, dd) in enumerate(r):
            coaster(p, w[0], w[1], end, x + dd / 2, y + h / 2 + (10 if n % 2 else -10), size, w[2] if len(w) > 2 else "", dd, 20 + n); x += dd - 14
        y += h - 16


def short():
    a0, z0 = SC[0][1], SC[-1][2]
    p = Page("nench-short", 1080, 1920, round(z0 - a0, 2), t0=a0, css=CSS, bg="#1c0f0a", title="ನೆಂಚ್ಕೊಳ್ಳೋಕೆ ಏನಿದೆ? #shorts")
    F = os.path.join(K, "nench-short", "assets", "img"); R = {r[0]: r[1] for r in ROWS()}; miss = []
    G = '<div style="position:absolute;inset:0;background:linear-gradient(0deg,transparent 12%,#0008 30%,transparent 52%)"></div>'
    for n, (k, a, b, row) in enumerate(SC):
        if not os.path.exists(os.path.join(F, k + ".jpg")): miss.append(k); continue
        dr = k in ("v_sixty", "v_nothing", "v_pickle")
        i = p.shot(k + ".jpg", a, b + (PULL if dr else 0), cam=(1.0, 1.08, 50, 40, 0, 0) if n % 2 else (1.08, 1.0, 50, 40, 0, 0), extra=G, z=10 if dr else 1, track=1 + n % 2, tin=TURN(-28 if n % 4 else 30) if k in ("v_five", "v_dance") else None)
        if dr: hand(p, b, y=760, w=860, W=1080); drag(p, i, b, W=1080)
        end = 78.3 if k == "v_dance" else b - (.3 if dr else 0)
        wrap(p, R[row], end, 70 if k == "v_cheers" else 84 if len(R[row]) > 2 else 112, 1395 if k == "v_cheers" else 1330)
    if "v_dance" not in miss:
        coaster(p, "ಏನಿದೆ?", 79.03, z0, 250, 1180, 104, "y"); coaster(p, "ಏನಿದೆ?", 80.4, z0, 830, 1180, 104, "y"); coaster(p, "ಏನೂ|ಇಲ್ಲ!", 81.12, z0, 540, 1440, 128, "r", z=32)
    for x in ((63.44, "ಏನೂ", "ಇಲ್ಲ!", 63.9, 65.2, "v_beg"), (68.14, "ಅದೂ", "ಇಲ್ಲ!", 68.7, 69.4, "v_pickle")):
        if x[5] not in miss: coaster(p, x[1] + "|" + x[2], x[0], x[4], 540, 1000 if x[5] == "v_beg" else 1010, 132, "r", z=33)
    p.write(os.path.join(K, "nench-short")); print("missing", miss)


if __name__ == "__main__":
    full(); short()
