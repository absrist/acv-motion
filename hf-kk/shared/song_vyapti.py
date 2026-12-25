"""ವ್ಯಾಪ್ತಿ ಪ್ರದೇಶದ ಹೊರಗೆ | Vyapti: the lady behind "out of coverage area" takes his side.
Her world = pasted telegram strips, his world = embossed label tape. A red telephone cord runs from her world into his."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = """@font-face{font-family:NK;src:url("assets/fonts/NotoSansKannada.ttf");font-weight:100 900;font-stretch:62.5% 100%}
@font-face{font-family:GS;src:url("assets/fonts/GoogleSans.ttf");font-weight:400 700}
.tx{font-family:NK,GS;font-stretch:80%;font-weight:700;line-height:1.52}
.tg .w{background:linear-gradient(178deg,#f4e9cd,#e4d3ab);color:#1f1a12;padding:.02em .3em .06em;box-shadow:0 .05em .14em #000a,inset 0 0 .3em #b89a5a55}
.tg .w:nth-child(4n+1){rotate:-1.3deg}.tg .w:nth-child(4n+2){rotate:.8deg}.tg .w:nth-child(4n+3){rotate:-.5deg}.tg .w:nth-child(4n){rotate:1.6deg}
.tg .b{background:linear-gradient(178deg,#b9242c,#981b22);color:#fff3dc}
.dy .w{color:#fff;letter-spacing:.03em;padding:.04em .4em .08em;border-radius:.08em;background:linear-gradient(#e11d3a,#b3102a 55%,#8f0b20);box-shadow:0 .06em .2em #000b,inset 0 .05em .05em #ffffff40;text-shadow:0 .03em .02em #0007,0 0 .25em #ffffff55}
.dy .b{background:linear-gradient(#10a05a,#077a41 55%,#045c30)}
.dy .w:nth-child(odd){rotate:-.7deg}.dy .w:nth-child(even){rotate:.7deg}
.plate{font-family:NK;font-stretch:90%;font-weight:800;color:#e0ab4d;text-shadow:0 -2px 1px #2a1405,0 2px 1px #ffe2a055,0 0 30px #ff9a2030;text-align:center}
.plate small{display:block;font:600 30px/1.4 GS;letter-spacing:.42em;color:#c98f3a}
.lamp{position:absolute;border-radius:50%;background:radial-gradient(#ffd97acc,#ff9a1e66 35%,#ff7a0000 70%);mix-blend-mode:screen;opacity:0}
.fade{position:absolute;inset:0;background:#000}"""
STAMP = ({"opacity": 0, "scale": 1.35}, {"opacity": 1, "scale": 1}, .13, "power3.out")
A = 137.56  # end of the first sung block of chorus 2

W = dict(
 intro=[[("ನೀವು", 2.0), ("ಕರೆ", 2.36)], [("ಮಾಡಿದ", 2.66)], [("ಚಂದಾದಾರರು...", 3.02)]], intro2=[[("dance", 6.1, "b")], [("ಮಾಡ್ತಿದ್ದಾರೆ", 6.62)]],
 v1=[[("ಮೂರು", 22.5), ("ತಿಂಗ್ಳು", 23.6)], [("ಒಂದು", 24.3), ("message", 25.0, "b"), ("ಇಲ್ಲ", 25.65)]], v2=[[("ಈಗ", 26.2), ("ಹನ್ನೊಂದು ಕಾಲು,", 26.8, "b")], [("ಯಾಕೋ", 28.3), ("ಗೊತ್ತಿಲ್ಲ", 29.1)]],
 v3=[[("“Miss you”", 30.1, "b"), ("ಅಂತ", 31.44)], [("ಬರ್ದಿದೀಯ", 32.1), ("ನೀನು", 33.12)]], v4=[[("Miss", 34.0), ("ಮಾಡಿದ್ದು", 34.5)], [("bus-ಅಲ್ಲ,", 35.68), ("ನನ್ನನ್ನು", 36.68, "b")]],
 p1=[[("ಜೇಬಲ್ಲಿ", 37.56), ("phone-u", 38.52, "b"), ("ನಡುಗ್ತಾನೇ ಇದೆ", 39.12)]], p2=[[("DJ beat-u", 40.94, "b"), ("ಅದ್ಕಿಂತ", 42.32), ("ಜೋರಾಗಿದೆ", 43.08)]],
 c1=[[("ವ್ಯಾಪ್ತಿ", 46.44, "b")], [("ಪ್ರದೇಶದ", 47.84)], [("ಹೊರಗಿದೀನಿ", 48.66)]], c2=[[("ನಿನ್", 50.4), ("tower", 51.44, "b")], [("ಸಿಗದ", 52.0), ("ಕಡೆ", 52.4), ("ಇದೀನಿ", 52.9)]],
 c3=[[("ಎಷ್ಟು", 54.26), ("ಸಲ", 55.3), ("ಮಾಡ್ತೀಯ", 55.9)], [("ಮಾಡು", 57.24, "b")]], c4=[[("ಈಗ", 58.16), ("ನನ್", 58.7), ("ಕಿವೀಲಿ", 59.3)], [("ಬೇರೆ", 60.48, "b"), ("ಹಾಡು", 61.06, "b")]],
 c5=[[("ವ್ಯಾಪ್ತಿ", 61.82, "b"), ("ಪ್ರದೇಶದ", 63.02), ("ಹೊರಗಿದೀನಿ", 63.88)]], c6=[[("ದಯವಿಟ್ಟು", 65.8), ("ಮತ್ತೆ...", 67.34), ("ಪ್ರಯತ್ನಿಸಬೇಡಿ!", 68.14, "b")]],
 bedi3=[[("ಪ್ರಯತ್ನಿಸ", 91.82), ("ಬೇಡಿ!", 92.64, "b")]],
 h=[[("ನಿನ್", 93.56), ("ಹೆಸ್ರ", 94.2)], [("ಪಕ್ಕದ", 94.56)], [("heart-u", 95.34, "b")], [("ತೆಗ್ದೆ", 96.28)]], pw=[[("ನಿನ್", 96.92), ("birthday", 97.4), ("ಇದ್ದ", 98.0)], [("password-u", 98.34, "b"), ("ಬದ್ಲಾಯ್ಸ್ದೆ", 99.42)]],
 s1=[[("ನೀನ್", 100.56), ("ಕೊಟ್ಟ", 101.72)], [("shirt-u", 102.2, "b")], [("ತಮ್ಮಂಗ್", 102.92), ("ಕೊಟ್ಟೆ", 103.92)]], s2=[[("ಅವ್ನಿಗೂ", 104.8), ("ಆಗ್ಲಿಲ್ಲ,", 105.32)], [("ಒರೆಸ್ಬಟ್ಟೆ", 106.08, "b"), ("ಮಾಡ್ಬಿಟ್ಟೆ", 107.02)]],
 q1=[[("ಜೇಬಲ್ಲಿ", 108.38)], [("phone-u", 109.0, "b")], [("ನಡುಗ್ತಾನೇ ಇದೆ", 109.6)]], q2=[[("DJ beat-u", 111.34, "b")], [("ಅದ್ಕಿಂತ", 112.78)], [("ಜೋರಾಗಿದೆ", 113.5)]],
 d1=[[("ವ್ಯಾಪ್ತಿ", 115.0, "b"), ("ಪ್ರದೇಶದ", 116.36)], [("ಹೊರಗಿದೀನಿ", 117.24)]], d2=[[("ನಿನ್", 119.0), ("tower", 120.04, "b"), ("ಸಿಗದ", 120.5)], [("ಕಡೆ", 120.9), ("ಇದೀನಿ", 121.4)]],
 d3=[[("ಎಷ್ಟು", 122.94), ("ಸಲ", 124.22)], [("ಮಾಡ್ತೀಯ", 124.8), ("ಮಾಡು", 125.86, "b")]], d4=[[("ಈಗ", 126.64), ("ನನ್ ಕಿವೀಲಿ", 128.04)], [("ಬೇರೆ ಹಾಡು", 129.08, "b")]],
 d5=[[("ವ್ಯಾಪ್ತಿ", 130.24, "b")], [("ಪ್ರದೇಶದ", 131.76)], [("ಹೊರಗಿದೀನಿ", 132.44)]], d6=[[("ದಯವಿಟ್ಟು", 134.28), ("ಮತ್ತೆ...", 135.9)], [("ಪ್ರಯತ್ನಿಸಬೇಡಿ!", 136.68, "b")]])


W["c2f"] = [W["c2"][0], W["c2"][1][:2], W["c2"][1][2:]]; W["pwf"] = [W["pw"][0], W["pw"][1][:1], W["pw"][1][1:]]; W["d4f"] = [W["d4"][0] + W["d4"][1]]


def T(k, x, y, size, cls="tg", css="", **kw):
    return dict(lines=W[k], x=x, y=y, size=size, cls=cls, css=css, t=W[k][0][0][1], lead=.04, style=STAMP, **kw)


# picture: start, end
CUT = dict(card=(0, 7.4), cobweb=(7.4, 15.7), wire=(15.7, 22.35), ex=(22.35, 30.0), gossip=(30.0, 33.95), bus=(33.95, 37.5),
 circle=(37.5, 46.3), tower=(46.3, 54.2), knit=(54.2, 58.1), dj=(58.1, 61.75), bouncer=(61.75, 69.72), noring=(69.72, 77.5), opsdance=(77.5, 84.4), torn=(84.4, 93.5),
 heart=(93.5, 96.88), password=(96.88, 100.5), shirt=(100.5, 104.75), rag=(104.75, 108.32), pocket=(108.32, 114.95), terrace=(114.95, 122.88), slips=(122.88, 126.6),
 headset=(126.6, 130.2), pull=(130.2, 139.3))
CUT.update(alone=(139.3, 146.9), thumb=(146.9, 154.1), inch=(150.05, 154.1), snatch=(154.1, 156.95), push=(156.95, 160.8), auto=(160.8, 168.5), party=(168.5, 176.5), exdance=(176.5, 181.1), empty=(181.1, 188.9), idli=(188.9, 195.59))
W.update(b1=[[("ಸುಳ್ಳು", 147.0), ("ಹೇಳಲ್ಲ,", 147.6)], [("ಒಂದ್ ಸಲ", 148.3), ("ಕೈ", 149.1), ("ಹೋಯ್ತು", 149.5)]], b2=[[("ಹಸಿರು", 150.2, "b"), ("button", 151.0, "b"), ("ಮೇಲೆ", 151.6)]], b2b=[[("ಬೆರಳು", 152.2), ("ನಿಂತೋಯ್ತು", 153.0)]],
 b3=[[("Friend-u", 154.2, "b"), ("phone", 154.7), ("ಕಿತ್ತು", 155.2)], [("ಜೇಬಲ್ಲಿಟ್ಟ", 156.0)]], b4=[[("“ಕುಣಿಯೋ ಲೋ”", 157.8, "b"), ("ಅಂತ", 158.8)], [("ಮಧ್ಯಕ್ಕೆ", 159.3), ("ತಳ್ಬಿಟ್ಟ!", 159.98)]],
 z1=[[("ವ್ಯಾಪ್ತಿ", 160.85, "b")], [("ಪ್ರದೇಶದ", 162.12)], [("ಹೊರಗಿದೀನಿ", 162.94)]], z2=[[("ನಿನ್", 164.9), ("tower", 165.72, "b")], [("ಸಿಗದ", 166.28), ("ಕಡೆ", 166.68)], [("ಇದೀನಿ", 167.18)]],
 z3=[[("ಎಷ್ಟು", 168.66), ("ಸಲ", 169.94), ("ಮಾಡ್ತೀಯ", 170.52), ("ಮಾಡು", 171.58, "b")]], z4=[[("ಈಗ", 172.36), ("ನನ್ ಕಿವೀಲಿ", 173.76), ("ಬೇರೆ ಹಾಡು", 174.80, "b")]], z5=[[("ಬೇಡಿ!", 176.7, "b"), ("ಬೇಡಿ!", 178.2, "b"), ("ಪ್ರಯತ್ನಿಸಬೇಡಿ!", 179.5)]],
 o1=[[("ನೀವು", 181.3), ("ಕರೆ", 181.92), ("ಮಾಡಿದ", 182.3)], [("ಚಂದಾದಾರರು...", 182.7)]], o2=[[("ಇನ್ನೂ", 184.9, "b")], [("dance", 185.64, "b"), ("ಮಾಡ್ತಿದ್ದಾರೆ", 186.6)]])

# cord paths on a 1920x1080 field, a different line every time
CORDS = ["M-80 930C300 760 520 1090 860 900S1420 620 2000 860", "M-80 180C420 60 700 420 1040 260S1560 40 2000 330", "M260 1160C380 700 900 980 960 560S1500 260 1640 -80",
         "M-80 560C260 300 520 820 820 560C980 420 1180 420 1160 580S900 720 940 540S1500 380 2000 620", "M2000 200C1500 420 1240 60 900 300S300 700 -80 520", "M-80 1010C500 1060 560 420 1010 470S1500 1010 2000 700",
         "M1700 1160C1540 820 1080 900 980 620S420 380 300 -80"]


X1 = 'stroke-dasharray="7 9" opacity=".75"'
X2 = 'stroke-dasharray="7 9" opacity=".6" transform="translate(0,-9)"'


def cord(p, t, k, dur=.5, hold=.0, z=30, W_=1920, H_=1080, vb="0 0 1920 1080"):
    """the red cord whips across the cut at t"""
    i = p.uid("c"); d = CORDS[k % len(CORDS)]; a, b = t - dur * .72, t + dur * .75 + hold
    v = p.vis(a, b)
    if not v: return
    ln = lambda c, w, x="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {x}/>'
    p.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="7" style="inset:0;z-index:{z}"><div class="in"><svg width="{W_}" height="{H_}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice" style="filter:drop-shadow(0 18px 14px #000a)">'
        f'<mask id="m{i}" maskUnits="userSpaceOnUse" x="-200" y="-200" width="2400" height="1600"><path id="p{i}" d="{d}" pathLength="1000" fill="none" stroke="#fff" stroke-width="60" stroke-dasharray="1000 1000"/></mask>'
        f'<g mask="url(#m{i})">{ln("#4d0a10", 42)}{ln("#a81c26", 35)}{ln("#bf2f38", 24, X1)}{ln("#df6a6e", 5, X2)}</g></svg></div></div>')
    p.tw(f"#p{i}", {"strokeDashoffset": 1000}, {"strokeDashoffset": 0}, a, dur * .72, "power2.in")
    p.tw(f"#p{i}", {"strokeDashoffset": 0}, {"strokeDashoffset": -1000}, t + hold, dur * .75, "power2.out")


def lamp(x, y, r, times, d=.34):
    return "".join(f'<div class="lamp" style="left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px"></div>' for _ in [0])


def full():
    p = Page("vyapti", 1920, 1080, 195.59, css=CSS, bg="#0d0a08", title="ವ್ಯಾಪ್ತಿ ಪ್ರದೇಶದ ಹೊರಗೆ | Vyapti Pradeshada Horage")
    s = lambda n, cam, texts=(), extra="", **k: p.shot(n + ".png", *CUT[n], cam=cam, texts=texts, extra=extra, **k)
    blink = lambda i, ts, d=.36: [p.tw(f"#{i} .lamp", {"opacity": 1}, {"opacity": 0}, t, d, "power1.in") for t in ts]
    beat = lambda a, b, k=1: [round(.58 + n * .4762 * k, 3) for n in range(500) if a <= .58 + n * .4762 * k < b]
    s("card", (1.0, 1.05, 62, 30, 0, 0), [T("intro", 56, 90, 80), T("intro2", 56, 500, 90)])
    i = p.shot("cobweb.png", *CUT["cobweb"], cam=(1.0, 1.1, 60, 40, 0, 0), extra=lamp(1140, 285, 420, 0) + '<div class="plate" style="position:absolute;left:0;right:0;top:796px;font-size:116px;line-height:1.2">ವ್ಯಾಪ್ತಿ ಪ್ರದೇಶದ ಹೊರಗೆ<small>OUT OF COVERAGE</small></div>')
    blink(i, beat(7.6, 15.6, 2), .8); p.tw(f"#{i} .plate", {"opacity": 0}, {"opacity": 1}, 8.6, 1.1, "power1.out")
    s("wire", (1.0, 1.07, 60, 40, 0, 0))
    s("ex", (1.0, 1.06, 66, 40, 0, 0), [T("v1", 262, 80, 66), T("v2", 262, 310, 60)])
    s("gossip", (1.0, 1.08, 50, 45, 0, 0), [T("v3", 1080, 770, 80)])
    s("bus", (1.05, 1.0, 40, 50, 0, 0), [T("v4", 60, 60, 80, "dy")])
    p.shot("circle.png", *CUT["circle"], cam=(1, 1, 50, 50, 0, 0), keys=[(37.5, 3.0, -240, -520), (39.3, 2.8, -224, -480), (41.0, 1.0, 0, 0, "power3.inOut"), (46.3, 1.08, 0, 0)],
           texts=[dict(T("p1", 90, 850, 78, "dy"), out=40.6), T("p2", 420, 905, 76, "dy")])
    s("tower", (1.0, 1.08, 70, 45, 0, 0), [T("c1", 90, 110, 92, "dy", out=50.2), T("c2f", 90, 110, 92, "dy")])
    i = s("knit", (1.0, 1.06, 70, 60, 0, 0), [T("c3", 940, 50, 82)])
    s("dj", (1.05, 1.0, 55, 40, 0, 0), [T("c4", 90, 540, 84, "dy")])
    s("bouncer", (1.0, 1.08, 70, 0, 0, 0), [T("c5", 60, 50, 80, "tg"), T("c6", 60, 185, 80, "tg")])
    fl = lambda t, x, y, sz, r, c="b": p.layer(f'<div class="tx dy" style="font-size:{sz}px;rotate:{r}deg"><span class="w {c}">ಬೇಡಿ!</span></div>', t, CUT["noring"][1], (x, y, 700, 260), z=12, anim=[(".w", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1}, t, .12, "power3.out")])
    p.shot("noring.png", *CUT["noring"], cam=(1.1, 1.0, 50, 90, 0, 0))
    fl(70.21, 70, 470, 104, -7, ""); fl(71.18, 1470, 500, 104, 6)
    p.layer('<div class="tx dy" style="font-size:104px"><span class="w">ಪ್ರಯತ್ನಿಸಬೇಡಿ!</span></div>', 72.1, CUT["noring"][1], (560, 690, 1000, 220), z=13, anim=[(".w", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1}, 72.1, .12, "power3.out")])
    n = p.n
    for q, t in ((n - 2, 74.03), (n - 1, 74.96), (n, 75.92)):
        p.js.append(f'tl.fromTo("#l{q} .in",{{scale:1.22}},{{scale:1,duration:.3,ease:"power2.out",immediateRender:false}},{t});')
    B = beat(77.4, 84.4, 2); ks = []
    for n, t in enumerate(B): ks += [(t, 1.05, 14 * (-1) ** n, 0, "power2.out"), (t + .5, 1.0, 0, 0, "power2.out")]
    p.shot("opsdance.png", *CUT["opsdance"], cam=(1, 1, 50, 60, 0, 0), keys=[(77.5, 1.08, 0, 0)] + [(a, b, c, d, e) for a, b, c, d, e in ks if a < 84.3])
    s("torn", (1.0, 1.08, 62, 35, 0, 0), [T("bedi3", 1090, 640, 104)])
    s("heart", (1.0, 1.06, 28, 20, 0, 0), [T("h", 44, 220, 74)])
    s("password", (1.0, 1.06, 60, 50, 0, 0), [T("pwf", 50, 40, 60)])
    s("shirt", (1.0, 1.05, 60, 50, 0, 0), [T("s1", 50, 300, 66, "dy")])
    s("rag", (1.0, 1.05, 45, 0, 0, 0), [T("s2", 70, 70, 68, "dy")])
    s("pocket", (1.0, 1.1, 50, 92, 0, 0), [T("q1", 90, 30, 74, "dy", out=111.1), T("q2", 90, 30, 74, "dy")])
    s("terrace", (1.0, 1.08, 60, 40, 0, 0), [T("d1", 80, 90, 78, "tg", out=118.8), T("d2", 80, 90, 78, "tg")])
    s("slips", (1.0, 1.06, 60, 60, 0, 0), [T("d3", 80, 90, 78)])
    s("headset", (1.0, 1.05, 60, 0, 0, 0), [T("d4f", 60, 14, 72)])
    s("pull", (1.0, 1.12, 60, 50, 0, 0), [T("d5", 80, 120, 80, "tg", out=134.0), T("d6", 80, 120, 80, "tg")])
    rest(p, s, fl, beat)
    for n, k in [("wire", 0), ("circle", 3), ("knit", 1), ("dj", 5), ("noring", 4), ("opsdance", 2), ("pocket", 6), ("slips", 1), ("alone", 0), ("snatch", 5), ("auto", 1), ("party", 3), ("empty", 4)]:
        cord(p, CUT[n][0], k)
    p.write(os.path.join(K, "vyapti"))


def rest(p, s, fl, beat):
    s("alone", (1.0, 1.1, 62, 40, 0, 0))
    # his thumb and her plug, one inch away at the same moment; the cord is the line between them
    a, b = CUT["thumb"]; m = CUT["inch"][0]
    p.shot("thumb.png", a, b, cam=(1, 1, 50, 50, 0, 0), keys=[(a, 1.0, 0, 0), (m, 1.05, 0, 0), (m + .45, 1.12, -640, -20, "power3.inOut"), (b, 1.18, -690, -40)], texts=[dict(T("b1", 60, 60, 88, "dy"), out=m - .1)])
    i = p.shot("inch.png", m, b, box=(960, 0, 960, 1080), pos="26% 50%", cam=(1.0, 1.1, 45, 50, 0, 0), z=3, track=2, tin=({"x": 960}, {"x": 0}, .45, "power3.out"))
    p.html.append(f'<div class="clip layer" id="dv" data-start="{m}" data-duration="{b - m:.3f}" data-track-index="6" style="inset:0;z-index:8"><div class="in"><svg width="1920" height="1080"><g fill="none" stroke-linecap="round"><path d="M960 -30C930 260 992 520 958 760S975 1000 960 1120" stroke="#4d0a10" stroke-width="38"/><path d="M960 -30C930 260 992 520 958 760S975 1000 960 1120" stroke="#a81c26" stroke-width="31"/><path d="M960 -30C930 260 992 520 958 760S975 1000 960 1120" stroke="#bf2f38" stroke-width="20" stroke-dasharray="7 9" opacity=".75"/></g></svg></div></div>')
    p.tw("#dv .in", {"x": 1000}, {"x": 0}, m, .45, "power3.out")
    for k, x, c in (("b2", 60, "dy"), ("b2b", 1040, "tg")):
        _, h = p.words(T(k, x, 890, 80, c), b)
        p.html.append(f'<div class="clip layer" id="dw{k}" data-start="{m}" data-duration="{b - m:.3f}" data-track-index="{8 if c == "dy" else 9}" style="inset:0;z-index:9"><div class="in">{h}</div></div>')
    s("snatch", (1.0, 1.08, 80, 20, 0, 0), [T("b3", 60, 770, 88, "dy")])
    s("push", (1.08, 1.0, 50, 60, 0, 0), [T("b4", 40, 868, 66, "dy")])
    s("auto", (1.0, 1.08, 60, 45, 0, 0), [dict(T("z1", 1340, 620, 86, "tg"), out=164.75), T("z2", 1340, 620, 86, "tg")])
    s("party", (1.0, 1.12, 50, 40, 0, 0), [dict(T("z3", 60, 900, 92, "dy"), out=172.25), T("z4", 60, 900, 92, "dy")])
    s("exdance", (1.08, 1.0, 60, 60, 0, 0), [T("z5", 60, 900, 92, "dy")])
    s("empty", (1.0, 1.12, 60, 60, 0, 0), [T("o1", 70, 110, 80, "tg"), T("o2", 70, 400, 96, "tg")])
    s("idli", (1.0, 1.08, 50, 50, 0, 0))
    i = p.uid("l"); p.html.append(f'<div class="clip layer" id="{i}" data-start="193.4" data-duration="2.19" data-track-index="6" style="inset:0;z-index:50"><div class="in" style="background:#000"></div></div>')
    p.tw(f"#{i} .in", {"opacity": 0}, {"opacity": 1}, 194.0, 1.4, "power1.in")


def short():
    """the switchboard stays on top with the words pasted on its wood; his night plays below; the cord hangs from the lit socket"""
    S0, S1 = 37.5, 77.5; PT, PH = 738, 1182; IW = round(PH * 16 / 9)
    p = Page("vyapti-short", 1080, 1920, S1 - S0, t0=S0, css=CSS + ".tx{line-height:1.46}", bg="#120a06", title="Vyapti Short")
    q = lambda cx: -max(0, min(IW - 1080, round(cx / 1920 * IW - 540)))
    def s(n, c0, c1=None, k0=1.0, k1=1.06, keys=None, oy=50):
        a, b = CUT[n]; c1 = c0 if c1 is None else c1; b = min(b, S1)
        p.shot(n + ".png", a, b, box=(0, PT, 1080, PH), imgcss=f"width:{IW}px;max-width:none;height:{PH}px", cam=(1, 1, 50, oy, 0, 0),
               keys=keys or [(a, k0, q(c0), 0), (b, k1, q(c1), 0)])
    a, b = CUT["circle"]; X = q(1000)
    s("circle", 0, keys=[(a, 2.7, -(1040 / 1920 * IW - 540) * 2.7, -(720 / 1080 * PH - PH / 2) * 2.7), (39.3, 2.55, -(1040 / 1920 * IW - 540) * 2.55, -(720 / 1080 * PH - PH / 2) * 2.55), (41.0, 1.0, X, 0, "power3.inOut"), (b, 1.05, X, 0)])
    s("tower", 1300, 1240); s("knit", 1130, 1170); s("dj", 1130, 1180); s("bouncer", 1180, 1150); s("noring", 960, 960, 1.12, 1.0, oy=90)
    i = p.layer('<img src="assets/img/panel.png" style="position:absolute;left:0;top:0"><div class="lamp" style="left:534px;top:391px;width:220px;height:220px"></div><div style="position:absolute;left:0;right:0;bottom:0;height:10px;background:#0008"></div>', S0, S1, (0, 0, 1080, 740), z=10, track=3, css="box-shadow:0 14px 30px #000c")
    for k in range(300):
        t = .58 + k * .9524
        if S0 <= t < S1 - .3: p.js.append(f'tl.fromTo("#{i} .lamp",{{opacity:1}},{{opacity:.15,duration:.7,immediateRender:false}},{t - S0:.3f});')
    def w(k, a, b, size, y=70, cls="tg"):
        L = W[k]; _, h = p.words(dict(lines=[[(x[0], x[1] - (.5 if x[1] < S0 + .1 else 0), *x[2:]) for x in l] for l in L], x=50, y=y, size=size, cls=cls, style=STAMP), b)
        v = p.vis(a, b); j = p.uid("l")
        p.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="4" style="inset:0;z-index:12"><div class="in">{h}</div></div>')
    W["p1s"] = [W["p1"][0][:2], W["p1"][0][2:]]; W["p2s"] = [W["p2"][0][:1], W["p2"][0][1:]]; W["c1s"] = [W["c1"][0] + W["c1"][1], W["c1"][2]]
    W["c5s"] = [W["c5"][0][:2], W["c5"][0][2:]]; W["c6s"] = [W["c6"][0][:2], W["c6"][0][2:]]; W["ns"] = [[("ಬೇಡಿ!", 70.21, "b"), ("ಬೇಡಿ!", 71.18, "b")], [("ಪ್ರಯತ್ನಿಸಬೇಡಿ!", 72.1)]]
    w("p1s", 37.5, 40.85, 112); w("p2s", 40.85, 46.3, 112); w("c1s", 46.3, 50.3, 112); w("c2", 50.3, 54.15, 112); w("c3", 54.15, 58.05, 98); w("c4", 58.05, 61.72, 112)
    w("c5s", 61.72, 65.7, 112); w("c6s", 65.7, 69.72, 112); w("ns", 69.72, S1, 124)
    p.write(os.path.join(K, "vyapti-short"))


if __name__ == "__main__":
    full(); short()
