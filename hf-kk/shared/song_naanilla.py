"""ನಾನಿಲ್ಲ | Naanilla: Deepu logs out of the meeting and runs to Gokarna; the office keeps washing up on the beach.
Office words = live captions of a video call. Beach words = letters pressed into sand (or floating on the sea)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORAL, YEL = "#ff5a36", "#ffd23f"
CSS = """.tx{font-family:AK,UB;font-stretch:125%;font-weight:650;line-height:1.22;color:#fff}
.cc{background:#101417e0;border-radius:22px;padding:.34em .7em .42em 2.1em;font-weight:560;box-shadow:0 10px 34px #0006}
.cc::before{content:"D";position:absolute;left:.52em;top:.5em;width:1.15em;height:1.15em;border-radius:50%;background:#2f7de1;font:700 .62em/1.85em UB;text-align:center;width:1.85em;height:1.85em}
.cc.m::before{content:"M";background:#c2452d}.cc.c::before{content:"C";background:#2c9a62}.cc .b{color:#ffd23f}
.sand{font-weight:800;color:#4a2408d9;mix-blend-mode:multiply;text-shadow:.018em .03em .012em #fff3dc99,-.012em -.02em .03em #3a1c0699}
.sand .w,.sea .w{display:inline-block}
.sea{font-weight:800;color:#ffffffe8;text-shadow:0 .05em .1em #04364f88,0 .5em .5em #ffffff22}
.pop{font-weight:800;color:#ff5a36;line-height:1.02;text-shadow:0 .03em 0 #b8290e,0 .08em .2em #0004}.pop .b{color:#ffd23f;text-shadow:0 .03em 0 #b98900,0 .08em .2em #0004}
.pop.wh{color:#fff;text-shadow:0 .03em .3em #0006}
.tile{position:absolute;overflow:hidden;background:#15191d;border-radius:14px}.tile .pic{position:absolute;inset:0;background-size:300% 300%}
.tile .nm{position:absolute;left:14px;bottom:12px;font:500 19px/1.7 UB;color:#fff;background:#000a;border-radius:8px;padding:0 12px}
.tile .bub{position:absolute;right:16px;top:14px;font-family:AK;font-stretch:125%;font-weight:800;font-size:58px;line-height:1.25;color:#fff;background:#ff5a36;border-radius:16px;padding:0 20px 4px;opacity:0}
.tile .av{position:absolute;inset:0;background:#22282e;opacity:0}.tile .av i{position:absolute;left:50%;top:46%;width:150px;height:150px;margin:-75px;border-radius:50%;background:#2f7de1;font:600 70px/150px UB;color:#fff;text-align:center;font-style:normal}
.bar{position:absolute;left:0;right:0;bottom:0;height:96px;background:#0c0f12}.btn{position:absolute;bottom:18px;width:60px;height:60px;border-radius:50%;background:#2b3238}.btn svg{position:absolute;inset:14px;width:32px;height:32px}
.end{width:120px;border-radius:30px;background:#e33b2e}.top{position:absolute;left:34px;top:0;font:500 22px/64px UB;color:#d7dde2}"""
STAMP = ({"opacity": 0, "y": 22, "scale": .92}, {"opacity": 1, "y": 0, "scale": 1}, .2, "back.out(1.8)")
PRESS = ({"opacity": 0, "scale": 1.22}, {"opacity": 1, "scale": 1}, .16, "power3.in")
CAP = ({"opacity": 0}, {"opacity": 1}, .08, "none")
NAMES = ["Shwetha, HR", "Rohit", "Meghana", "Prakash, Finance", "Manager", "Deepu", "Intern", "Forehead", "Cat"]
MIC = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><rect x="9" y="3" width="6" height="11" rx="3" fill="#fff"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'
CAM = '<svg viewBox="0 0 24 24" fill="#fff"><rect x="3" y="7" width="12" height="10" rx="2"/><path d="M16 11l5-3v8l-5-3z"/></svg>'

CUT = dict(call=(0, 14.65), desk=(14.65, 27.9), lift=(27.9, 34.85), shout=(34.85, 42.1), bag=(42.1, 45.6), gate=(45.6, 49.85), leave=(49.85, 53.9), crawl=(53.9, 57.8),
 car=(57.8, 60.95), grave=(60.95, 64.4), jump=(64.4, 67.95), seaoffice=(67.95, 71.65), cricket=(71.65, 78.9), hammock=(78.9, 85.4), banana=(85.4, 91.3), sandoffice=(91.3, 95.05),
 mails=(95.05, 98.75), flyer=(98.75, 101.9), feet=(101.9, 105.9), glasses=(105.9, 107.7), mats=(107.7, 113.42), shake=(113.42, 115.85),
 window=(115.85, 121.2), managerdance=(121.2, 129.6), grid2=(129.6, 137.0), conga=(137.0, 143.6), catroom=(143.6, 150.2))

W = dict(
 title=[[("ನಾನಿಲ್ಲ", 22.07)]],
 a1=[[("ಒಂಬತ್", 35.0), ("ಗಂಟೆ", 35.6), ("ಆಯ್ತು,", 36.0), ("meeting-u", 36.7, "b"), ("ಶುರು", 37.7)]], a2=[[("“ದೀಪು,", 40.2, "b"), ("ಎಲ್ಲಿದೀಯ", 40.8), ("ಗುರು?”", 41.5)]], a2b=[[("Manager-u", 38.34, "b"), ("ಕೂಗಿದ್ರು", 39.2)]],
 a3=[[("Laptop-u", 42.2, "b"), ("ಮುಚ್ಚಿ", 43.5)], [("bag-ಅಲ್", 44.1), ("ಹಾಕ್ದೆ", 44.5), ("ಚಡ್ಡಿ", 45.0, "b")]],
 a4=[[("ಹೊರಗಡೆ", 45.65), ("ಕಾಯ್ತಿದೆ", 46.95)], [("ಚೇತನ್", 47.45, "b"), ("ಹಳೇ", 48.0), ("ಗಾಡಿ", 48.6)]],
 a5=[[("ಹುಡುಕ್ಬೇಡಿ", 54.0), ("ನನ್ನ,", 54.6)], [("ನಾನ್", 55.3), ("ಈಗ", 55.7), ("out-u!", 56.15, "b")]],
 e1=[[("ಇಲ್ಲ", 57.9), ("ಇಲ್ಲ,", 58.35)], [("ನಾನಿಲ್ಲ!", 59.43, "b")]], e2=[[("Call-u", 61.0), ("ಮಾಡಿ,", 61.7)], [("ಎತ್ತಲ್ಲ!", 62.1)]], e3=[[("ಇಲ್ಲ", 64.5), ("ಇಲ್ಲ,", 65.3), ("ನಾನಿಲ್ಲ!", 65.9, "b")]],
 e4=[[("January-ವರ್ಗೂ", 68.0)], [("ಸಿಗಲ್ಲ!", 70.05)]], f1=[[("ಇಲ್ಲ", 71.8), ("ಇಲ್ಲ,", 72.77)], [("ನಾನಿಲ್ಲ!", 73.3, "b")]], f2=[[("January-ವರ್ಗೂ", 76.1), ("ಸಿಗಲ್ಲ!", 77.54, "b")]],
 g1=[[("“Urgent”", 95.19, "b"), ("ಅಂತ", 95.84), ("ಬಂತು", 96.3)], [("ಹನ್ನೊಂದು", 96.71), ("mail-u", 97.69)]], g2=[[("ತೆಗ್ದು", 98.93), ("ನೋಡಿದ್ರೆ", 99.4)], [("year end", 100.1), ("sale-u", 101.1, "b")]],
 g3=[[("ಗೋಕರ್ಣ", 102.0), ("beach-ಅಲ್ಲಿ", 102.9)], [("ಕಾಲ್", 104.0), ("ಚಾಚಿ", 104.4), ("ಕೂತೆ", 104.9)]], g4=[[("ಪಕ್ಕದ್", 106.0), ("mat-ಅಲ್ಲಿ", 106.6)], [("ಯಾರು?", 107.2)]],
 g5=[[("ನಮ್", 107.8), ("manager-u", 108.6, "b"), ("ಮತ್ತೆ!", 109.5)]],
 w1=[[("ಇಲ್ಲ", 115.94), ("ಇಲ್ಲ,", 116.46)], [("ನಾವಿಲ್ಲ!", 117.42, "b")]], w2=[[("Call-u", 118.8), ("ಮಾಡಿ,", 119.85)], [("ಎತ್ತಲ್ಲ!", 120.22, "b")]])
FINAL = dict(m1=[[("ಇಲ್ಲ", 122.6), ("ಇಲ್ಲ,", 123.5), ("ನಾವಿಲ್ಲ!", 124.0, "b")]], m2=[[("January-ವರ್ಗೂ", 125.9), ("ಸಿಗಲ್ಲ!", 128.2, "b")]])
W.update(FINAL)


def T(k, x, y, size, cls="cc", css="", **kw):
    st = PRESS if "sand" in cls else CAP if "cc" in cls else STAMP
    return dict(lines=W[k], x=x, y=y, size=size, cls=cls, css=css, t=W[k][0][0][1], lead=.04, style=st, **kw)


def pulse(p, sel, on, off, t, d, ease="power2.in", start=None):
    """state on at t, back to off after d; nothing shows before t"""
    t = round(t - p.t0, 3)
    if t < 0: return
    p.js.append(f'tl.set("{sel}",{json.dumps(start or off)},0);tl.set("{sel}",{json.dumps(on)},{t});tl.to("{sel}",{{...{json.dumps(off)},duration:{d},ease:"{ease}"}},{t});')


def bubble(p, sel, t, end):
    t = round(t - p.t0 - .03, 3)
    if t < 0: return
    p.js.append(f'tl.set("{sel}",{{opacity:0,scale:.4}},0);tl.to("{sel}",{{opacity:1,scale:1,duration:.1,ease:"back.out(2)"}},{t});tl.to("{sel}",{{opacity:0,duration:.1}},{round(end - p.t0, 3)});')


def tile(n, x, y, w, h, img="grid.png", nm=True, more="", cls=""):
    c, r = n % 3, n // 3
    return (f'<div class="tile t{n} {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="pic" style="background-image:url(assets/img/{img});background-size:304% 304%;background-position:{(c * 1.013 + .007) / 2.04 * 100:.1f}% {(r * 1.013 + .007) / 2.04 * 100:.1f}%"></div>{more}'
            + (f'<div class="nm">{NAMES[n]}</div>' if nm else "") + "</div>")


def buttons(cx, y=0):
    return (f'<div class="bar"></div><div class="btn bm" style="left:{cx - 190}px">{MIC}</div><div class="btn bv" style="left:{cx - 100}px">{CAM}</div>'
            f'<div class="btn" style="left:{cx - 10}px"><svg viewBox="0 0 24 24" fill="#fff"><circle cx="5" cy="12" r="2.4"/><circle cx="12" cy="12" r="2.4"/><circle cx="19" cy="12" r="2.4"/></svg></div>'
            f'<div class="btn end" style="left:{cx + 80}px"><svg viewBox="0 0 24 24" fill="#fff" style="left:44px"><path d="M2 14c5-6 15-6 20 0l-3 3-4-2v-3c-2-.6-4-.6-6 0v3l-4 2z"/></svg></div>')


def pos(n, w=526, h=296, x0=157, y0=70, g=14): return x0 + (n % 3) * (w + g), y0 + (n // 3) * (h + g), w, h


def full():
    p = Page("naanilla", 1920, 1080, 150.2, css=CSS, bg="#0c0f12", title="ನಾನಿಲ್ಲ | Naanilla")
    s = lambda n, cam, texts=(), extra="", **k: p.shot(n + ".png", *CUT[n], cam=cam, texts=texts, extra=extra, **k)
    # 1. the call: everyone says "no" in turn
    a, b = CUT["call"]
    ts = [1.84, 2.54, 3.02, 3.95, 4.4, 5.0, 5.8, 6.26, 6.72, 7.21, 7.66, 8.15, 8.7, 9.5, 9.96, 10.43, 10.91, 11.37, 11.83, 12.31, 13.22, 13.85, 14.15]
    order = [4, 0, 3, 7, 2, 6, 1, 4, 8, 0, 3, 6, 7, 1, 2, 4, 0, 6, 3, 5, 5, 5, 5]
    bub = lambda n: "".join(f'<div class="bub k{i}">ಇಲ್ಲ</div>' for i, o in enumerate(order) if o == n)
    ui = "".join(tile(n, *pos(n), more=bub(n)) for n in range(9)) + '<div class="top">Monday stand-up &nbsp; 9:00 AM</div>' + buttons(960)
    i = p.layer(f'<div class="ui" style="position:absolute;inset:0;transform-origin:1500px 526px">{ui}</div>', a, b, (0, 0, 1920, 1080), z=1, track=1)
    for k, t in enumerate(ts):
        bubble(p, f"#{i} .k{k}", t, min(t + .5, b - .12)); pulse(p, f"#{i} .t{order[k]}", {"boxShadow": "0 0 0 6px #ffd23f"}, {"boxShadow": "0 0 0 0px #ffd23f"}, t, .5)
    p.tw(f"#{i} .ui", {"scale": 1}, {"scale": 1.05}, 0, 11.4); p.tw(f"#{i} .ui", {"scale": 1.05, "x": 0}, {"scale": 2.6, "x": -540}, 11.4, 1.5, "power3.inOut")
    # 2. on top a shirt and a tie ... below
    p.shot("desk.png", *CUT["desk"], cam=(1, 1, 50, 50, 0, 0), keys=[(14.65, 2.3, -1104, 552), (20.1, 2.4, -1152, 576), (20.95, 2.3, -960, -350, "power3.inOut"), (21.5, 2.3, -960, -360), (22.05, 1.0, 0, 0, "power4.inOut"), (27.9, 1.05, 0, 0)],
           texts=[T("title", 44, 120, 172, "pop")])
    s("lift", (1.0, 1.07, 50, 60, 0, 0))
    s("shout", (1.0, 1.06, 50, 40, 0, 0), [dict(T("a1", 90, 920, 52), out=38.0), dict(T("a2b", 90, 920, 52), out=39.95), T("a2", 90, 920, 60, "cc m")])
    s("bag", (1.08, 1.0, 60, 50, 0, 0), [T("a3", 50, 760, 58)])
    s("gate", (1.0, 1.06, 50, 60, 0, 0), [T("a4", 60, 60, 60)])
    # 3. mute, video off, log out
    a, b = CUT["leave"]; X, Y, TW, TH = 70, 78, 1390, 782
    sm = "".join(tile(n, 1486, 78 + k * 199, 330, 186) for k, n in enumerate((4, 0, 3, 8)))
    big = tile(5, X, Y, TW, TH, more='<div class="av"><i>D</i></div>')
    i = p.layer(f'<div class="ui" style="position:absolute;inset:0;transform-origin:50% 100%">{big}{sm}<div class="top">Monday stand-up &nbsp; 9:14 AM</div>{buttons(760)}</div>'
                '<div class="left" style="position:absolute;inset:0;background:#0c0f12;opacity:0;text-align:center;color:#fff;font:500 74px/1.3 UB;padding-top:360px">You left the meeting<br><span style="display:inline-block;margin-top:46px;font-size:30px;line-height:76px;padding:0 44px;border-radius:40px;background:#2f7de1">Rejoin</span></div>', a, b, (0, 0, 1920, 1080), z=1, track=1)
    red = lambda c, t: pulse(p, f"#{i} .{c}", {"backgroundColor": "#e33b2e", "scale": 1.7}, {"backgroundColor": "#e33b2e", "scale": 1}, t, .25, "power2.out", {"backgroundColor": "#2b3238", "scale": 1})
    red("bm", 50.0); red("bv", 50.95); p.tw(f"#{i} .av", {"opacity": 0}, {"opacity": 1}, 51.05, .06); pulse(p, f"#{i} .end", {"scale": 1.6}, {"scale": 1}, 52.0, .25, "power2.out")
    p.tw(f"#{i} .left", {"opacity": 0}, {"opacity": 1}, 52.55, .08)
    for w, t, e in (("Mute-u...", 50.0, 50.6), ("video off-u...", 50.62, 51.98), ("log out-u", 52.0, 52.55)):
        p.layer(f'<div class="tx cc" style="position:absolute;left:0;bottom:0;font-size:74px">{w}</div>', t - .04, e, (110, 640, 1200, 190), z=5)
    s("crawl", (1.0, 1.06, 62, 55, 0, 0), [T("a5", 60, 60, 66)])
    # 4. drop: one new place for every "illa"
    s("car", (1.08, 1.0, 50, 60, 0, 0), [T("e1", 50, 110, 128, "pop")])
    s("grave", (1.0, 1.08, 68, 65, 0, 0), [T("e2", 150, 330, 116, "sand", "transform:perspective(1100px) rotateX(34deg);transform-origin:0 100%;", cam=True)])
    s("jump", (1.0, 1.1, 66, 60, 0, 0), [T("e3", 44, 84, 98, "pop")])
    s("seaoffice", (1.0, 1.05, 50, 60, 0, 0), [T("e4", 50, 318, 112, "sea")])
    s("cricket", (1.0, 1.08, 55, 60, 0, 0), [dict(T("f1", 60, 50, 120, "pop"), out=75.6), T("f2", 60, 50, 100, "pop")])
    s("hammock", (1.0, 1.07, 50, 50, 0, 0)); s("banana", (1.06, 1.0, 50, 50, 0, 0)); s("sandoffice", (1.0, 1.06, 50, 60, 0, 0))
    # 5. the office washes up
    s("mails", (1.0, 1.06, 60, 70, 0, 0), [T("g1", 960, 330, 80, "sand", "transform:perspective(1100px) rotateX(28deg);", cam=True)])
    s("flyer", (1.05, 1.0, 40, 50, 0, 0), [T("g2", 60, 60, 80, "pop wh")])
    s("feet", (1.0, 1.05, 50, 60, 0, 0), [T("g3", 60, 60, 80, "pop wh")])
    s("glasses", (1.0, 1.12, 62, 38, 0, 0), [T("g4", 150, 640, 62, "sand", cam=True)])
    chat = [("m", "ದೀಪು?", 110.3, 300), ("", "...Sir?", 111.2, 400), ("m", "ನಾನೂ ಇಲ್ಲ.", 111.8, 500), ("m", "ನೀನೂ ಇಲ್ಲ.", 112.55, 600), ("m", "ಸರೀನಾ?", 113.12, 700)]
    p.shot("mats.png", *CUT["mats"], cam=(1, 1, 50, 50, 0, 0), keys=[(107.7, 1.88, -820, 330), (108.7, 1.88, -820, 330), (109.5, 1.0, 0, 0, "power3.inOut"), (113.42, 1.03, 0, 0)], texts=[dict(T("g5", 330, 930, 84, "pop wh"), out=110.1)])
    for m, w, t, y in chat:
        side = "right:0" if m else "left:0"
        p.layer(f'<div class="tx cc {m}" style="position:absolute;{side};top:0;font-size:46px">{w}</div>', t - .03, CUT["mats"][1], (690, y - 40, 580, 110), z=6)
    s("shake", (1.0, 1.05, 50, 60, 0, 0), [dict(lines=[[("ಸರಿ", 113.5), ("sir!", 114.1, "b")]], x=640, y=150, size=130, cls="pop wh", t=113.5, style=STAMP)])
    # 6. everybody is out
    s("window", (1.0, 1.05, 60, 40, 0, 0), [dict(T("w1", 70, 300, 132, "pop"), out=118.6), T("w2", 70, 300, 132, "pop")])
    s("managerdance", (1.08, 1.0, 55, 60, 0, 0), [dict(T("m1", 60, 940, 100, "pop"), out=125.6), T("m2", 60, 940, 100, "pop")])
    a, b = CUT["grid2"]; ui = "".join(tile(n, *pos(n), more=tile(n, 0, 0, 526, 296, "beachgrid.png", False, cls="bt") + '<div class="bub">ಇಲ್ಲ</div>') for n in range(9)) + '<div class="top">Monday stand-up &nbsp; 5:58 PM</div>' + buttons(960)
    i = p.layer(f'<div class="ui" style="position:absolute;inset:0;transform-origin:50% 45%">{ui}</div>', a, b, (0, 0, 1920, 1080), z=1, track=1)
    for n, t in zip((4, 0, 6, 2, 3, 7, 1, 5), (130.0, 130.9, 131.5, 132.6, 133.3, 134.0, 134.7, 135.6)):
        p.tw(f"#{i} .t{n} .bt", {"clipPath": "circle(0% at 50% 50%)"}, {"clipPath": "circle(75% at 50% 50%)"}, t, .3, "power2.out")
        bubble(p, f"#{i} .t{n} > .bub", t + .03, t + .75); pulse(p, f"#{i} .t{n}", {"boxShadow": "0 0 0 6px #ffd23f"}, {"boxShadow": "0 0 0 0px #ffd23f"}, t, .7)
    p.js.append(f'tl.set("#{i} .t8 .bt",{{opacity:0}},0);'); p.tw(f"#{i} .ui", {"scale": 1}, {"scale": 1.06}, a, b - a)
    s("conga", (1.0, 1.06, 55, 55, 0, 0)); s("catroom", (1.0, 1.35, 46, 40, 0, 0))
    i = p.uid("l"); p.html.append(f'<div class="clip layer" id="{i}" data-start="148.4" data-duration="1.8" data-track-index="6" style="inset:0;z-index:50"><div class="in" style="background:#000"></div></div>')
    p.tw(f"#{i} .in", {"opacity": 0}, {"opacity": 1}, 148.9, 1.1, "power1.in")
    p.write(os.path.join(K, "naanilla"))


def short():
    S0, S1 = 49.85, 85.4; PH = 1420; PT = 500; IW = round(PH * 16 / 9)
    p = Page("naanilla-short", 1080, 1920, round(S1 - S0, 2), t0=S0, css=CSS + ".mk{position:absolute;left:0;top:500px;width:1080px;height:1420px;overflow:hidden;-webkit-mask-image:linear-gradient(#0000,#000 190px)}.bl{position:absolute;left:-200px;top:-140px;width:1480px;height:1100px;filter:blur(38px);background-size:cover}", bg="#0c0f12", title="Naanilla Short")
    q = lambda cx: -max(0, min(IW - 1080, round(cx / 1920 * IW - 540)))
    a, b = CUT["leave"]
    small = "".join(tile(n, 30 + k * 260, 1210, 240, 200, nm=False) for k, n in enumerate((4, 0, 3, 8)))
    i = p.layer(f'<div class="ui" style="position:absolute;inset:0"><div class="top" style="top:120px;font-size:32px">Monday stand-up &nbsp; 9:14 AM</div>'
                f'<div class="tile t5" style="left:30px;top:420px;width:1020px;height:760px"><div class="pic" style="left:-170px;width:1360px;background-image:url(assets/img/grid.png);background-size:304% 304%;background-position:99.7% 49.7%"></div><div class="av"><i>D</i></div><div class="nm" style="font-size:30px">Deepu</div></div>{small}'
                f'<div style="position:absolute;left:0;top:1430px;width:1080px;height:130px;transform:scale(1.5);transform-origin:50% 0">{buttons(570).replace("background:#0c0f12", "")}</div></div>'
                '<div class="left" style="position:absolute;inset:0;background:#0c0f12;opacity:0;text-align:center;color:#fff;font:500 84px/1.25 UB;padding-top:640px">You left<br>the meeting<br><span style="display:inline-block;margin-top:60px;font-size:42px;line-height:110px;padding:0 70px;border-radius:60px;background:#2f7de1">Rejoin</span></div>', a, b, (0, 0, 1080, 1920), z=1, track=1)
    for c, t in (("bm", 50.0), ("bv", 50.95)): pulse(p, f"#{i} .{c}", {"backgroundColor": "#e33b2e", "scale": 1.6}, {"backgroundColor": "#e33b2e", "scale": 1}, t, .25, "power2.out", {"backgroundColor": "#2b3238", "scale": 1})
    p.tw(f"#{i} .av", {"opacity": 0}, {"opacity": 1}, 51.05, .06); pulse(p, f"#{i} .end", {"scale": 1.5}, {"scale": 1}, 52.0, .25, "power2.out"); p.tw(f"#{i} .left", {"opacity": 0}, {"opacity": 1}, 52.55, .08)
    for w, t, e in (("Mute-u...", S0 + .04, 50.6), ("video off-u...", 50.62, 51.98), ("log out-u", 52.0, 52.55)):
        p.layer(f'<div class="tx cc" style="position:absolute;left:0;top:0;font-size:96px">{w}</div>', t - .04, e, (40, 220, 1040, 190), z=5)

    def s(n, c0, c1, txt, size=150, y=170, cls="pop", k1=1.06, out=None):
        a, b = CUT[n]
        j = p.uid("s"); v = p.vis(a, b)
        t = "".join(p.words(dict(T(k, 50, y, z, cls), **({"out": o} if o else {})), b)[1] for k, z, o in txt)
        p.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="1" style="inset:0;z-index:1"><div class="in"><div class="bl" style="background-image:url(assets/img/{n}.png);background-position:{c0 / 19.2:.0f}% 0"></div><div class="mk"><img src="assets/img/{n}.png" style="position:absolute;left:0;top:0;width:{IW}px;height:{PH}px;transform-origin:0 60%"></div>{t}</div></div>')
        p.tw(f"#{j} .mk img", {"x": q(c0), "scale": 1}, {"x": q(c1) - 40, "scale": k1}, a, b - a)
    W["a5s"] = [[("ಹುಡುಕ್ಬೇಡಿ", 54.0), ("ನನ್ನ,", 54.6)], [("ನಾನ್ ಈಗ", 55.3), ("out-u!", 56.15, "b")]]
    W["e3s"] = [W["e3"][0][:2], W["e3"][0][2:]]; W["f2s"] = [[W["f2"][0][0]], [W["f2"][0][1]]]
    s("crawl", 1240, 1220, [("a5s", 104, None)], y=210, cls="pop wh"); s("car", 1000, 1020, [("e1", 176, None)]); s("grave", 1300, 1340, [("e2", 160, None)], cls="pop wh"); s("jump", 1300, 1320, [("e3s", 176, None)])
    s("seaoffice", 900, 980, [("e4", 128, None)], y=220, cls="sea"); s("cricket", 1000, 1040, [("f1", 176, 75.7), ("f2s", 128, None)]); s("hammock", 1000, 1040, [])
    p.write(os.path.join(K, "naanilla-short"))


if __name__ == "__main__":
    full(); short()
