"""ಇನ್ನೂ time-u ಇದೆ | Innu Time Ide: a bag 3 kg over, a gate that closes in 10 minutes, so everyone eats the chakli.
Choruses = words flip in on a hanging split-flap board. Verses = italic ink on the X-ray, cream on the photos.
The rubber curtain of the X-ray machine sweeps across at section changes."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = """@font-face{font-family:TK;src:url("assets/fonts/TiroKannada-Italic.ttf")}
@font-face{font-family:IS;src:url("assets/fonts/InstrumentSerif-Italic.ttf")}
.tx{font-family:IS,TK;line-height:1.36}
.cr{color:#fff3da;text-shadow:0 .03em .06em #000c,0 .04em .45em #000d}.cr .b{color:#ffb45a}
.ink{color:#14235f;text-shadow:0 0 .3em #fff,0 0 .3em #fff,0 0 .12em #fff}.ink .b{color:#d4520a}
.sh{position:absolute;inset:0}
.bd{position:absolute;inset:0;transform-origin:50% -200px}
.rod{position:absolute;top:-400px;height:400px;width:10px;background:linear-gradient(90deg,#3a3a3a,#8b8b8b 40%,#2b2b2b)}
.box{position:absolute;inset:0;border-radius:14px;background:linear-gradient(#17191c,#0b0c0e);box-shadow:0 24px 50px #000b,inset 0 0 0 3px #3b3f45,inset 0 3px 0 3px #5d636b}
.hd{position:absolute;left:28px;right:28px;top:12px;display:flex;justify-content:space-between;align-items:center;font:600 26px/1.3 AK;letter-spacing:.06em;color:#ffc94a}
.hd svg{height:28px;vertical-align:-6px;margin-right:12px}.hd b{color:#fff;font-weight:700;background:#0a0b0c;border-radius:6px;padding:1px 12px 0;margin:0 6px;font-size:30px}
.hd .red{color:#ff5a3c}
.rw{position:absolute;left:0;right:0;display:flex;justify-content:center;gap:.36em;font-family:AK;font-weight:600;font-stretch:88%;color:#fdf6e3}
.wd{display:flex;gap:.055em}.wd.b{color:#ffc94a}
.t{position:relative;min-width:.8em;height:1.5em;padding:0 .1em;border-radius:.09em;background:linear-gradient(#454a51 0,#30343a 49%,#050505 49%,#050505 51.6%,#2a2d32 51.6%,#1e2024 100%);box-shadow:inset 0 .025em 0 #ffffff30,0 .04em .08em #000,0 0 0 .02em #0a0a0a}
.t i{font-style:normal;display:block;text-align:center;line-height:1.56em;opacity:0;white-space:pre}.t .d{position:absolute;inset:0;color:#fdf6e3aa}
.t:after{content:"";position:absolute;left:0;right:0;top:49.6%;height:.022em;background:#000b}
.st{position:absolute;top:-60px;width:232px;height:1200px;background:linear-gradient(90deg,#050505,#23262a 18%,#15171a 60%,#050505);box-shadow:0 0 30px #000}
.fade{position:absolute;inset:0;background:#000}"""
RISE = ({"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, .3, "power2.out")
AKS = re.compile(r"[\u0C85-\u0CB9\u0CDE](?:\u0CCD[\u0C95-\u0CB9\u0CDE])*[\u0CBE-\u0CCD\u0C82\u0C83\u0CD5\u0CD6]*|.")
PLANE = '<svg viewBox="0 0 24 24" fill="#ffc94a"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.500V22l3.500-1 3.500 1v-1.500L13 19v-5.500z"/></svg>'
ROD = '<div class="rod" style="left:14%"></div><div class="rod" style="right:14%"></div>'
RND = "ಮಕಸತಲBR4ರನಗ7ಪಚK2ಯ"

W = dict(
 a1=[[("Terminal two-ಅಲ್ಲಿ", 25.72, "b")], [("ಐದ್ ಜನ,", 26.9), ("ಒಂದ್", 27.5), ("trolley", 28.2, "b")]],
 a2=[[("ಸಚಿನ್", 30.42), ("bag-u", 31.2, "b"), ("ತುಂಬಾ", 31.65)], [("ಅವ್ರಮ್ಮನ್", 32.15), ("ಚಕ್ಲಿ", 33.18, "b")]],
 a3=[[("Twenty-three", 35.18, "b"), ("kilo", 35.95), ("limit-u,", 36.55)], [("ಇಪ್ಪತ್ತಾರು", 37.85, "b"), ("ಇತ್ತು", 38.6)]],
 a4=[[("ಉಪ್ಪಿನಕಾಯಿ", 39.2, "b"), ("ತೆಗೆಯಲ್ಲ", 41.05)], [("ಅಂತ", 42.03), ("ಅಮ್ಮಂದು", 42.5), ("ಪಟ್ಟು", 43.8, "b")]],
 a5=[[("ಯಾರೂ", 45.3), ("ಏನೂ", 46.1)], [("ಹೇಳ್ತಿಲ್ಲ", 47.3)]],
 a6=[[("ಎಲ್ರೂ", 49.85), ("ಗಡಿಯಾರ", 50.55, "b"), ("ನೋಡ್ತಿದ್ವಲ್ಲ", 51.5)]],
 v1=[[("Last bench-ಅಲ್ಲಿ", 85.32, "b")], [("ಮಲ್ಗಿರ್ತಿದ್ದ", 86.65), ("ಕಳ್ಳ", 87.86)]],
 v2=[[("ಈಗ", 89.66), ("Toronto-ಗೆ", 90.0, "b"), ("ಹೊರಟ,", 90.8)], [("ನಂಬೋಕೇ", 91.45), ("ಆಗಲ್ಲ", 92.62)]],
 v3=[[("ನನ್", 94.7), ("ಹತ್ರ", 95.08), ("ತಗೊಂಡಿದ್", 95.45)], [("ಮುನ್ನೂರು", 96.75, "b"), ("ಬಾಕಿ", 97.92, "b")]],
 v4=[[("ಅದನ್", 98.62), ("ಕೊಡೋಕಾದ್ರೂ", 100.3)], [("ವಾಪಸ್", 101.7), ("ಬಾ,", 102.2), ("ಪಾಪಿ!", 102.66, "b")]],
 b1=[[("Security line-ಅಲ್ಲಿ", 124.52, "b")], [("ತಿರುಗಿ", 126.22), ("ನೋಡ್ದ", 126.72)]],
 b2=[[("ಕೈ", 127.32), ("ಎತ್ತಿ", 127.7), ("ಅದೇ", 128.12)], [("ಹಳೇ", 128.45), ("step-u", 128.8, "b"), ("ಹಾಕ್ದ", 129.2)]],
 b3=[[("ಅಲ್ಲಿದ್ದ", 129.9), ("officer-u", 130.6, "b")], [("ನಕ್ಬಿಟ್ಟ", 131.42)]],
 b4=[[("ನಮ್", 132.35), ("ಸಚಿನ್-u", 132.98, "b"), ("ಹೊರಟೇಬಿಟ್ಟ", 133.72)]],
 o1=[[("ಹೋದ್ನಾ?", 154.2)]], o2=[[("ಹೋದ.", 155.5, "b")]],
 o3=[[("...ಚಕ್ಲಿ", 156.62, "b"), ("ಇಲ್ಲೇ", 157.5)], [("ಬಿಟ್ಟೋಗಿದಾನೆ.", 157.84)]])

CUT = dict(officer=(0, 5.7), packing=(5.7, 10.6), road=(10.6, 15.7), mirror=(15.7, 20.5), ceiling=(20.5, 25.62), kerb=(25.62, 30.15), xbag=(30.15, 35.0), scale=(35.0, 39.08), jar=(39.08, 45.15),
 tears=(45.15, 49.7), clock=(49.7, 53.88), eat=(53.88, 59.75), share=(59.75, 64.7), drum=(64.7, 69.3), hug=(69.3, 75.0), xwallet=(75.0, 79.9), cricket=(79.9, 85.2),
 bench=(85.2, 89.5), snow=(89.5, 94.6), notes=(94.6, 98.5), pockets=(98.5, 104.1), dance2=(104.1, 110.2), ride=(110.2, 115.0), stage=(115.0, 119.7), xempty=(119.7, 124.4),
 turn=(124.4, 127.22), step2=(127.22, 129.8), laugh=(129.8, 132.25), gone=(132.25, 134.75), glass=(134.75, 139.35), **{"return": (139.35, 144.6)}, copy=(144.6, 149.4), plane=(149.4, 154.05),
 dawnhall=(154.05, 156.5), seat=(156.5, 163.0), window=(163.0, 169.0), tea=(169.0, 174.3))
D = 179.64


def T(k, x, y, size, cls="cr", css="", **kw):
    return dict(lines=W[k], x=x, y=y, size=size, cls=cls, css=css, t=W[k][0][0][1], lead=.05, style=RISE, **kw)


def board(p, a, b, box, rows, size, n="10", drop=False, z=20, head=True, red=False, first=None, lo=0):
    """rows: list of lists of (word, time, 'b'); n: minutes left on the clock"""
    x, y, w, h = box; v = p.vis(a, b)
    if not v: return
    i = p.uid("bd"); out = []; top = 62 + lo if head else 0; rh = (h - top - 14) / len(rows)
    for r, row in enumerate(rows):
        ws = []
        for wd in row:
            j = p.uid("f"); g = AKS.findall(wd[0])
            ws.append(f'<span class="wd {wd[2] if len(wd) > 2 else ""}" id="{j}">' + "".join(
                f'<span class="t"><i class="f">{c}</i><i class="d d1">{RND[(p.n * 7 + q * 5) % len(RND)]}</i><i class="d d2">{RND[(p.n * 3 + q * 11 + 4) % len(RND)]}</i></span>' for q, c in enumerate(g)) + "</span>")
            t = max(wd[1] - p.t0 - .16, 0.02); st = min(.035, .3 / len(g))
            for sel, on, off in ((".d1", 0, .07), (".d2", .07, .14)):
                p.js.append(f'tl.fromTo("#{j} {sel}",{{opacity:0}},{{opacity:1,duration:.001,stagger:{st:.3f}}},{t + on:.3f}).to("#{j} {sel}",{{opacity:0,duration:.001,stagger:{st:.3f}}},{t + off:.3f});')
            p.js.append(f'tl.fromTo("#{j} .f",{{opacity:0}},{{opacity:1,duration:.001,stagger:{st:.3f}}},{t + .14:.3f});')
            p.js.append(f'tl.fromTo("#{j} .t",{{scaleY:.72}},{{scaleY:1,duration:.1,stagger:{st:.3f},ease:"steps(3)"}},{t + .02:.3f});')
        out.append(f'<div class="rw" style="top:{top + r * rh + (rh - size * 1.5) / 2:.0f}px;font-size:{size}px">{"".join(ws)}</div>')
    hd = "" if not head else (f'<div class="hd" style="top:{12 + lo}px"><span>{PLANE}ನಿರ್ಗಮನ &nbsp;TORONTO</span><span class="{"red" if red else ""}">GATE <b>{n}</b> ನಿಮಿಷ</span></div>' if n else f'<div class="hd" style="top:{12 + lo}px"><span>{PLANE}ನಿರ್ಗಮನ &nbsp;TORONTO</span><span class="red">GATE <b>ಮುಚ್ಚಿದೆ</b></span></div>')
    p.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="6" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z};overflow:visible"><div class="in"><div class="bd">'
                  f'{ROD if y < 400 else ""}<div class="box">{hd}{"".join(out)}</div></div></div></div>')
    if drop and y < 400:
        p.tw(f"#{i} .in", {"y": -y - h - 40}, {"y": 0}, a, .55, "back.out(1.1)")
        p.tw(f"#{i} .bd", {"rotation": 1.6}, {"rotation": 0}, a + .1, 1.5, "elastic.out(1,0.45)")
    elif drop: p.tw(f"#{i} .in", {"y": 1080 - y + 30}, {"y": 0}, a, .5, "back.out(1.1)")
    return i


def curtain(p, t, W_=1920, H_=1080):
    """the rubber strips of the X-ray machine, pushed aside from left to right"""
    v = p.vis(t - .4, t + .46)
    if not v: return
    i = p.uid("cu"); n = 9 if W_ > 1200 else 6; step = W_ / n
    p.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="8" style="inset:0;z-index:40"><div class="in">' + "".join(
        f'<div class="st" style="left:{k * step - 12:.0f}px;width:{step + 24:.0f}px;height:{H_ + 160}px"></div>' for k in range(n)) + "</div></div>")
    p.js.append(f'tl.fromTo("#{i} .st",{{x:{-W_ - 80},skewX:14}},{{x:0,skewX:0,duration:.3,ease:"power2.in",stagger:{{each:.012,from:"end"}}}},{max(t - p.t0 - .4, 0):.3f})'
                f'.fromTo("#{i} .st",{{x:0,skewX:0}},{{x:{W_ + 80},skewX:-16,duration:.34,ease:"power2.in",stagger:{{each:.012,from:"end"}},immediateRender:false}},{t - p.t0 + .02:.3f});')


GL = '<div class="sh" style="background:linear-gradient(90deg,#000b,#0006 38%,transparent 62%)"></div>'
GR = '<div class="sh" style="background:linear-gradient(270deg,#000b,#0006 38%,transparent 62%)"></div>'
GB = '<div class="sh" style="background:linear-gradient(0deg,#000d,#0007 24%,transparent 46%)"></div>'
GT = '<div class="sh" style="background:linear-gradient(180deg,#000b,#0006 22%,transparent 42%)"></div>'
INO = lambda a, b, c: [[("ಇನ್ನೂ", a), ("time-u", b, "b"), ("ಇದೆ", c)]]
GATE = lambda a, b, c, d, e: [[("Gate-u", a, "b"), ("ಮುಚ್ಚೋಕೆ", b)], [("ಹತ್", c), ("ನಿಮಿಷ", d), ("ಇದೆ", e)]]
HADU = lambda a, b, c, d, e: [[("ಇನ್ನೊಂದ್", a, "b"), ("ಹಾಡು", b), ("ಇದೆ", c)], [("ಅಳೋದ್", d), ("ಆಮೇಲೆ", e)]]
W["a2f"] = [W["a2"][0] + W["a2"][1]]
W["a5f"] = [W["a5"][0] + W["a5"][1]]
BELT = lambda a, b, s=.8, dy=-90: [(a, s, 1900, dy), (a + .75, s, 0, dy, "power3.out"), (b, s * 1.05, -30, dy)]


def full():
    p = Page("innu", 1920, 1080, D, css=CSS, bg="#0c0d0f", title="ಇನ್ನೂ time-u ಇದೆ | Innu Time Ide")
    have = lambda n: os.path.exists(os.path.join(K, "innu", "assets", "img", n + ".jpg"))

    def s(n, cam, texts=(), extra="", **k):
        if have(n): return p.shot(n + ".jpg", *CUT[n], cam=cam, texts=texts, extra=extra, **k)
        print("missing", n)
    c = lambda n: CUT[n]
    s("officer", (1.0, 1.1, 78, 40, 0, 0))
    s("packing", (1.0, 1.07, 45, 45, 0, 0))
    s("road", (1.08, 1.0, 50, 30, 0, 0))
    s("mirror", (1.0, 1.08, 50, 45, 0, 0))
    s("ceiling", (1.0, 1.12, 50, 60, 0, 0), extra='<div class="sh" style="background:#0005"></div>')
    a, b = c("ceiling")
    board(p, a, b, (150, 330, 1620, 420), [[("ಇನ್ನೂ", 21.15), ("time-u", 21.6, "b"), ("ಇದೆ", 22.2)]], 150, n="10", drop=True)
    s("kerb", (1.0, 1.06, 45, 60, 0, 0), [T("a1", 80, 800, 96)], GB)
    p.shot("xbag.jpg", *c("xbag"), cam=(1, 1, 50, 50, 0, 0), keys=BELT(*c("xbag")), texts=[T("a2f", 150, 900, 104, "ink")])
    s("scale", (1.0, 1.06, 72, 90, 0, 0), [T("a3", 64, 44, 84)], '<div class="sh" style="background:radial-gradient(1300px 420px at 20% 0,#000c,transparent)"></div>')
    s("jar", (1.0, 1.08, 75, 35, 0, 0), [T("a4", 80, 800, 96)], GB)
    s("tears", (1.0, 1.08, 40, 35, 0, 0), [T("a5f", 80, 910, 104)], GB)
    s("clock", (1.06, 1.0, 50, 20, 0, 0), [T("a6", 80, 910, 104)], GB)
    s("eat", (1.0, 1.07, 40, 70, 0, 0))
    a, b = c("eat"); BX = (930, 36, 940, 226)
    board(p, a, 56.62, BX, INO(53.99, 55.43, 56.06), 82, drop=True); board(p, 56.62, b, BX, INO(56.85, 57.94, 58.58), 82)
    s("share", (1.06, 1.0, 60, 30, 0, 0)); board(p, *c("share"), (1000, 742, 880, 300), GATE(59.91, 60.61, 62.0, 62.9, 63.58), 72)
    s("drum", (1.0, 1.07, 35, 30, 0, 0)); board(p, *c("drum"), (1080, 742, 800, 300), HADU(64.83, 65.47, 66.08, 66.85, 67.95), 72, n="7")
    s("hug", (1.0, 1.1, 50, 40, 0, 0)); board(p, *c("hug"), (490, 812, 940, 226), INO(69.39, 71.2, 72.92), 82, n="7")
    if have("xwallet"): p.shot("xwallet.jpg", *c("xwallet"), cam=(1, 1, 50, 50, 0, 0), keys=BELT(*c("xwallet"), .92, 0))
    s("cricket", (1.0, 1.08, 45, 45, 0, 0))
    s("bench", (1.0, 1.06, 50, 60, 0, 0), [T("v1", 80, 800, 94)], GB)
    s("snow", (1.0, 1.07, 45, 40, 0, 0), [T("v2", 1070, 790, 86, "ink")])
    s("notes", (1.0, 1.06, 50, 50, 0, 0), [T("v3", 80, 800, 94)], GB)
    s("pockets", (1.0, 1.06, 50, 50, 0, 0), [T("v4", 80, 800, 94)], GB)
    s("dance2", (1.0, 1.06, 50, 30, 0, 0)); a, b = c("dance2"); BX = (490, 846, 940, 226)
    board(p, a, 107.0, BX, INO(104.4, 105.77, 106.46), 82, n="4", drop=True); board(p, 107.0, b, BX, INO(107.3, 108.25, 108.8), 82, n="4")
    s("ride", (1.08, 1.0, 50, 50, 0, 0)); board(p, *c("ride"), (1000, 742, 880, 300), GATE(110.33, 111.0, 112.4, 113.2, 113.9), 72, n="4")
    s("stage", (1.0, 1.08, 50, 40, 0, 0)); board(p, *c("stage"), (1090, 760, 800, 300), HADU(115.1, 115.7, 116.3, 117.1, 118.42), 72, n="4")
    if have("xempty"): p.shot("xempty.jpg", *c("xempty"), cam=(1, 1, 50, 50, 0, 0), keys=BELT(*c("xempty"), .8, -90))
    board(p, *c("xempty"), (490, 836, 940, 226), INO(119.83, 121.2, 122.8), 82, n="1", red=True)
    s("turn", (1.0, 1.06, 50, 40, 0, 0), [T("b1", 80, 800, 94)], GB)
    s("step2", (1.0, 1.05, 50, 40, 0, 0), [T("b2", 80, 800, 94)], GB)
    s("laugh", (1.0, 1.06, 50, 30, 0, 0), [T("b3", 80, 800, 94)], GB)
    s("gone", (1.08, 1.0, 50, 60, 0, 0), [T("b4", 80, 910, 100)], GB)
    s("glass", (1.0, 1.08, 50, 45, 0, 0)); a, b = c("glass")
    board(p, a, 136.75, BX, INO(134.87, 135.65, 136.1), 82, n="1", red=True, drop=True); board(p, 136.75, b, BX, INO(136.95, 138.1, 138.66), 82, n="1", red=True)
    s("return", (1.0, 1.08, 50, 40, 0, 0)); board(p, *c("return"), (490, 742, 940, 300), [[("ಮುಂದಿನ್", 139.6), ("ವರ್ಷ", 140.6)], [("ಅವ್ನ್", 141.3), ("return-u", 142.0, "b"), ("ಇದೆ", 143.5)]], 72, n=None)
    s("copy", (1.0, 1.06, 50, 50, 0, 0)); board(p, *c("copy"), (560, 742, 800, 300), HADU(144.8, 145.5, 146.09, 146.9, 147.95), 72, n=None)
    s("plane", (1.06, 1.0, 50, 30, 0, 0)); board(p, *c("plane"), BX, INO(149.57, 151.2, 152.6), 82, n=None)
    s("dawnhall", (1.0, 1.06, 50, 60, 0, 0), [T("o1", 160, 160, 120), T("o2", 160, 330, 120)], GT)
    s("seat", (1.0, 1.14, 50, 55, 0, 0), [T("o3", 100, 60, 96)], GT)
    s("window", (1.0, 1.07, 55, 40, 0, 0)); s("tea", (1.0, 1.1, 70, 60, 0, 0))
    # last: the closed board flips back
    a = CUT["tea"][1]
    board(p, a, 176.42, (-60, -60, 2040, 1200), [[("ಮುಚ್ಚಿದೆ", a + .3)]], 330, head=False, z=30)
    board(p, 176.4, D, (-60, -60, 2040, 1200), [[("ಇನ್ನೂ", 176.55), ("time-u", 176.85, "b"), ("ಇದೆ", 177.2)]], 160, head=False, z=31)
    for t in (CUT["xbag"][0], CUT["xwallet"][0], CUT["bench"][0], CUT["xempty"][0], CUT["turn"][0], CUT["glass"][0]): curtain(p, t)
    i = p.uid("l"); p.html.append(f'<div class="clip layer" id="{i}" data-start="178.2" data-duration="{D - 178.2:.2f}" data-track-index="9" style="inset:0;z-index:50"><div class="in fade"></div></div>')
    p.tw(f"#{i} .in", {"opacity": 0}, {"opacity": 1}, 178.5, 1.1, "power1.in")
    p.html.insert(0, "")
    p.html = [h.replace('<img src="assets/img/x', '<img class="xr" src="assets/img/x') for h in p.html]  # only the X-ray pictures get white around them
    p.css += ".xr{box-shadow:0 0 0 1500px #fff;outline:8px solid #fff;outline-offset:-5px}"
    p.write(os.path.join(K, "innu"))


def short():
    a0, z0 = 30.15, 74.2
    p = Page("innu-short", 1080, 1920, round(z0 - a0, 2), t0=a0, css=CSS, bg="#0c0d0f", title="ಇನ್ನೂ time-u ಇದೆ #shorts")
    F = os.path.join(K, "innu-short", "assets", "img"); miss = []
    G = '<div class="sh" style="background:linear-gradient(0deg,transparent 14%,#0009 27%,transparent 46%)"></div>'

    def s(n, a, b, cam, texts=(), extra="", **k):
        if os.path.exists(os.path.join(F, n + ".jpg")): p.shot(n + ".jpg", a, b, cam=cam, texts=texts, extra=extra, **k)
        else: miss.append(n)
    def X(k, y, size, cls="cr"):
        return dict(lines=W[k], x=0, y=y, size=size, cls=cls, css="width:1080px;text-align:center;", t=W[k][0][0][1], lead=.05, style=RISE)
    GU = '<div class="sh" style="background:linear-gradient(180deg,#000b,#0009 22%,transparent 36%)"></div>'
    s("v_bag", 30.15, 39.08, (1.0, 1.08, 50, 45, 0, 0), [dict(X("a2", 215, 116), out=34.75), X("a3", 235, 96)], GU)  # words on top: the scale must stay readable
    s("v_jar", 39.08, 45.15, (1.0, 1.08, 55, 35, 0, 0), [X("a4", 1240, 104)], G)
    s("v_clock", 45.15, 53.88, (1.08, 1.0, 50, 30, 0, 0), [dict(X("a5", 1240, 116), out=49.4), dict(X("a6", 1240, 104), lines=[W["a6"][0][:2], W["a6"][0][2:]])], G)
    BX = (-14, -30, 1108, 490); BY = (-14, -30, 1108, 550)  # one big board along the top edge, pictures pushed down under it
    LO = lambda px: dict(imgcss=f"translate:0 {px}px")
    INV = lambda a, b, c: [[("ಇನ್ನೂ", a), ("time-u", b, "b"), ("ಇದೆ", c)]]
    s("v_eat", 53.88, 59.75, (1.0, 1.06, 50, 30, 0, 0), **LO(150))
    board(p, 53.88, 56.62, BX, INV(53.99, 55.43, 56.06), 96, lo=150); board(p, 56.62, 59.75, BX, INV(56.85, 57.94, 58.58), 96, lo=150)
    s("v_share", 59.75, 64.7, (1.06, 1.0, 50, 30, 0, 0), **LO(225)); board(p, 59.75, 64.7, BY, GATE(59.91, 60.61, 62.0, 62.9, 63.58), 88, lo=150)
    s("v_drum", 64.7, 69.3, (1.0, 1.06, 50, 30, 0, 0), **LO(150)); board(p, 64.7, 69.3, BY, HADU(64.83, 65.47, 66.08, 66.85, 67.95), 88, n="7", lo=150)
    s("v_hug", 69.3, z0, (1.0, 1.06, 50, 30, 0, 0), **LO(160)); board(p, 69.3, z0, BX, INV(69.39, 71.2, 72.92), 96, n="7", lo=150)
    curtain(p, 39.08, 1080, 1920); curtain(p, 53.88, 1080, 1920)
    p.write(os.path.join(K, "innu-short")); print("missing", miss)


if __name__ == "__main__":
    full(); short()
