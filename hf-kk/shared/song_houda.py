"""ಹೌದಾ? | Houda? : Vicky pitches in 9 slides while the restaurant closes. Words are printed on things in the room."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK, PAP, ORG = "#12372a", "#f6f3ea", "#c4512d"
CSS = f""".tx{{font-family:AK,UB;font-stretch:125%;font-weight:420;line-height:1.16;color:{PAP};letter-spacing:-.005em}}
.tx .b{{font-weight:800}}.ink{{color:{INK};font-weight:480;mix-blend-mode:multiply}}.lit{{text-shadow:0 0 22px #0009,0 2px 5px #0007}}
.big{{font-weight:250;line-height:1.02}}.dim{{position:absolute;inset:0;background:#05070c;opacity:0}}
.lab{{position:absolute;font:600 24px/1.2 UB;color:{INK};text-align:center;width:300px}}.lab small{{display:block;font-weight:400;font-size:18px;color:{ORG};margin-top:4px}}
.cap{{position:absolute;font:500 26px/1.3 UB;color:{INK}}}
.zone{{position:absolute;inset:0;background:{PAP}}}.zone .tx{{color:{INK};font-weight:430}}"""

# words: (text, time, 'b' = the one heavy word)
W = dict(
 hm=[[("ಹ್ಮ್...", 2.54)]], title=[[("ಹೌದಾ?", 4.32)]],
 table=[[("Corner", 13.54), ("table-ಅಲ್ಲಿ", 14.3, "b")], [("ಕೂತಿದ್ದೆ", 16.23), ("ನಾನು", 17.39)]],
 chips=[[("ಕೇಳ್ದೇನೇ", 18.78, "b"), ("ಬಂದು", 19.62), ("ಕೂತ್ಕೊಂಡ", 20.89), ("ಇವ್ನು", 21.9)]],
 beam=[[("ಹೆಸ್ರು", 23.16), ("ವಿಕ್ಕಿ", 23.7, "b"), ("ಅಂತೆ", 24.35)]],
 team=[[("startup-u", 25.16), ("founder-u", 26.69, "b")]],
 hq=[[("Office-u", 27.84), ("ಅಂದ್ರೆ", 28.6)], [("ಅವ್ರಮ್ಮನ್", 29.36), ("kitchen-u", 30.3, "b"), ("counter-u", 31.42)]],
 nap=[[("ಹೇಳು ಹೇಳು,", 32.52)], [("ಕೇಳ್ತಿದೀನಿ", 33.76, "b")]],
 phone=[[("Phone-u", 36.76, "b"), ("ನೋಡ್ತಾ", 37.2)], [("ತಲೆ ಆಡ್ಸ್ತಿದೀನಿ", 37.75)]],
 c1=[[("ಹೌದಾ?", 41.48, "hd")], [("ಅಯ್ಯೋ ಪಾಪ", 42.7, "b")]], c2=[[("ಹೌದಾ?", 44.4, "hd")], [("ಆಮೇಲ್", 44.95, "b")], [("ಏನಾಯ್ತಪ್ಪ", 45.4, "b")]],
 c3=[[("ಹೌದಾ?", 46.75, "hd")], [("ನಿಜವಾಗ್ಲೂನಾ", 47.4, "b")]], c4=[[("ಹೌದಾ?", 49.05, "hd")], [("...ನಾನ್ ಏನ್", 49.6, "b")], [("ಮಾಡ್ಲಣ್ಣ", 50.2, "b")]],
 rep=[[("ನಾನ್ ಏನ್", 54.66)], [("ಮಾಡ್ಲಣ್ಣ", 55.3, "b")]],
 bmw=[[("BMW", 58.8, "b")], [("ಇದ್ಯಂತೆ", 61.5, "t")]], car=[[("service-ಗೆ", 62.6, "b")], [("ಕೊಟ್ಟಿದಾನಂತೆ", 63.76)]],
 goa=[[("Goa-ಲಿ", 65.06), ("villa", 66.0, "b"), ("ಅಂತೆ,", 66.45)], [("key-u", 67.2, "b"), ("ಕಳ್ದೋಗಿದ್ಯಂತೆ", 68.22)]],
 gym=[[("Gym-ಗೆ", 69.74, "b"), ("ಹೋಗ್ತಾನಂತೆ", 70.78)], [("ದಿನಾ", 72.0), ("ಐದ್ ಗಂಟೆಗೆ", 72.88)]],
 stairs=[[("ನಾಲ್ಕ್", 74.34, "b"), ("ಮೆಟ್ಲು", 75.0), ("ಹತ್ತಿ", 75.8)], [("ಉಸ್ರು", 76.3), ("ಬಿಡ್ತಿದ್ದ", 76.92), ("ಆಗ್ಲೇ", 77.98)]],
 d1=[[("ಹೌದಾ?", 78.96), ("ಅಯ್ಯೋ ಪಾಪ", 79.92, "b")]], d2=[[("ಹೌದಾ?", 81.6, "hd")], [("ಆಮೇಲ್ ಏನಾಯ್ತಪ್ಪ", 82.24, "b")]],
 d3=[[("ಹೌದಾ?", 83.96, "hd")], [("ನಿಜವಾಗ್ಲೂನಾ", 84.6, "b")]], d4=[[("ಹೌದಾ?", 86.1, "hd")], [("...ನಾನ್ ಏನ್ ಮಾಡ್ಲಣ್ಣ", 86.8, "b")]],
 bill=[[("Bill-u", 88.46, "b"), ("ಬಂತು.", 89.0)]], wal=[[("ಅವ್ನ್ ಹತ್ರ", 89.8), ("wallet-u", 90.76, "b"), ("ಇಲ್ಲ.", 92.0)], [("“ಮರ್ತ್ ಬಂದೆ”", 92.65), ("ಅಂದ.", 94.7)]],
 dead=[[("ನಾನ್", 95.34)], [("ನಗ್ಲಿಲ್ಲ.", 95.9, "b")]], card=[[("ನನ್", 97.14), ("card-u", 97.6, "b")], [("ಕೊಟ್ಟೆ.", 98.92)]],
 stand=[[("ಎದ್", 99.74)], [("ನಿಂತೆ", 100.3)], [("ಮೆಲ್ಲ.", 101.36, "b")]], own=[[("ಆ", 101.9)], [("startup-u", 102.2, "b")], [("ನಂದು.", 103.6, "")]],
 not_=[[("ನಿಂದಲ್ಲ.", 104.46, "b")]], he=[[("ಹೌ...", 107.86)], [("ಹೌದಾ?", 108.6)]])
 
W.update(team2=[[("startup-u", 25.16)], [("founder-u", 26.69, "b")]], hq2=[[("Office-u", 27.84), ("ಅಂದ್ರೆ", 28.6)], [("ಅವ್ರಮ್ಮನ್", 29.36)], [("kitchen-u", 30.3, "b"), ("counter-u", 31.42)]],
 c2s=[[("ಹೌದಾ?", 44.4, "hd")], [("ಆಮೇಲ್ ಏನಾಯ್ತಪ್ಪ", 44.95, "b")]], c4s=[[("ಹೌದಾ?", 49.05, "hd")], [("...ನಾನ್ ಏನ್ ಮಾಡ್ಲಣ್ಣ", 49.6, "b")]])


def T(k, x, y, size, cls="lit", css="", cam=False, **kw):
    return dict(lines=W[k], x=x, y=y, size=size, cls=cls, css=css, cam=cam, t=W[k][0][0][1], **kw)


# id: image, start, end
CUT = dict(plug=(0, 2.4), face=(2.4, 8.2), outside=(8.2, 13.4), table=(13.4, 18.65), chips=(18.65, 23.05), beam=(23.05, 25.1), team=(25.1, 27.78),
 hq=(27.78, 32.45), napkin=(32.45, 36.68), phone=(36.68, 41.36), waiter=(41.36, 44.28), cook=(44.28, 46.62), guard=(46.62, 48.95), dog=(48.95, 51.5),
 shoulder=(51.5, 54.55), users=(54.55, 58.7), cloth=(58.7, 62.5), car=(62.5, 64.95), villa=(64.95, 69.62), gym=(69.62, 74.22), stairs=(74.22, 78.85),
 empty=(78.85, 81.48), mop=(81.48, 83.84), asleep=(83.84, 85.98), last=(85.98, 88.34), bill=(88.34, 89.7), wallet=(89.7, 95.22), deadpan=(95.22, 97.02),
 card=(97.02, 99.6), owner0=(99.6, 101.8), owner=(101.8, 104.35), shock=(104.35, 109.42), exit=(109.42, 113.6), morning=(113.6, 119.08))


def full():
    p = Page("houda", 1920, 1080, 119.08, css=CSS, bg="#0b0d0c", title="ಹೌದಾ? | Houda?")
    BIG = ".s{}"  # second line of a chorus is smaller, see css
    s = lambda n, cam, texts=(), extra="", **k: p.shot(n + ".png", *CUT[n], cam=cam, texts=texts, extra=extra, **k)
    s("plug", (1.0, 1.16, 30, 55, 0, 0))
    i = s("face", (1.0, 1.1, 42, 24, 0, 0), [T("hm", 1160, 300, 84), T("title", 1150, 420, 186, "lit big")], '<div class="dim"></div>')
    p.tw(f"#{i} .dim", {"opacity": .93}, {"opacity": 0}, 2.4, .18, "power4.out")
    p.shot("outside.png", *CUT["outside"], cam=(1.12, 1.0, 62, 45, 0, 0), texts=[dict(lines=[[("A pitch", 9.4), ("in 9 slides", 9.9, "b")]], x=700, y=965, size=50, cls="lit", t=9.4)])
    s("table", (1.0, 1.05, 60, 60, 0, 0), [T("table", 1070, 925, 45, "ink", cam=True)])
    s("chips", (1.04, 1.0, 50, 60, 0, 0), [T("chips", 640, 965, 56, "ink", cam=True)])
    s("beam", (1.0, 1.05, 55, 30, 0, 0), [T("beam", 60, 905, 62)])
    labs = "".join(f'<div class="lab" style="left:{x}px;top:896px">{a}<small>{b}</small></div>' for x, a, b in
        [(247, "CEO", "Vicky"), (518, "Tech", "V. Kumar"), (785, "Finance", "Mr. Vicky"), (1058, "Intern", "Vicky Jr."), (1345, "Security", "Vicky Sir")])
    a, b = CUT["team"]
    i = p.shot("", a, b, cam=(1.0, 1.0, 50, 50, 0, 0), extra=f'<div class="zone"></div><div class="cap" style="left:90px;top:36px">VickyVerse &nbsp; 2 / 9</div><div class="ph" style="position:absolute;left:160px;top:0;width:1600px;height:884px;overflow:hidden"><img src="assets/img/team.png" style="width:1600px;height:900px"></div>' + labs + '<div class="cap" style="left:90px;top:80px;font-weight:800;font-size:40px;width:200px">Our<br>team</div>', texts=[])
    _, h = p.words(T("team", 480, 982, 64, ""), b); p.html[-1] = p.html[-1].replace('</div></div>', '</div></div>', 1)[:-12] + h.replace('class="tx ', 'class="tx dk ') + "</div></div>"
    s("hq", (1.0, 1.05, 56, 88, 0, 0), [T("hq", 318, 945, 42, "ink", "transform:perspective(900px) rotateX(18deg);", True)])
    s("napkin", (1.03, 1.1, 60, 70, -20, 0), [T("nap", 1190, 850, 62, "ink", "transform:rotate(2deg);", True)])
    p.shot("phone.png", *CUT["phone"], keys=[(36.68, 1.0, 0, 0), (38.7, 1.04, 0, 0), (39.9, 2.3, -50, -560, "power2.inOut"), (41.36, 2.36, -52, -575)], cam=(1, 1, 50, 50, 0, 0), texts=[T("phone", 1330, 520, 58, "ink", cam=True)])
    s("waiter", (1.06, 1.0, 60, 40, 0, 0), [T("c1", 90, 380, 74)])
    s("cook", (1.0, 1.07, 60, 40, 0, 0), [T("c2", 1500, 330, 48)])
    s("guard", (1.06, 1.0, 62, 40, 0, 0), [T("c3", 70, 400, 62)])
    s("dog", (1.0, 1.08, 66, 40, 0, 0), [T("c4", 1430, 300, 58)])
    s("shoulder", (1.0, 1.05, 62, 40, 0, 0))
    s("users", (1.08, 1.0, 45, 40, 0, 0), [T("rep", 590, 800, 110, "lit")])
    s("cloth", (1.0, 1.05, 50, 60, 0, 0), [T("bmw", 610, 470, 280, "ink fleet", cam=True)], '')
    s("car", (1.0, 1.06, 40, 60, 0, 0), [T("car", 1130, 130, 64, "ink", "transform:rotate(8deg);", True)])
    s("villa", (1.0, 1.08, 58, 85, 0, 0), [T("goa", 150, 870, 58, "ink", cam=True)])
    s("gym", (1.05, 1.0, 55, 60, 0, 0), [T("gym", 850, 90, 56, "lit", cam=True)])
    s("stairs", (1.0, 1.05, 50, 50, 0, 0), [T("stairs", 110, 150, 62, "ink", cam=True)])
    # chorus 2: with every "houda?" one lamp less
    for n, cam, tx, t in [("empty", (1.0, 1.08, 57, 25, 0, 0), T("d1", 900, 930, 76, "lit"), 78.96), ("mop", (1.0, 1.05, 60, 70, 0, 0), T("d2", 330, 110, 68), 81.6),
                          ("asleep", (1.06, 1.0, 55, 50, 0, 0), T("d3", 60, 640, 62), 83.96), ("last", (1.0, 1.06, 50, 50, 0, 0), T("d4", 80, 110, 68), 86.1)]:
        i = s(n, cam, [tx], '<div class="dim"></div>')
        p.tw(f"#{i} .dim", {"opacity": 0}, {"opacity": .3}, t, .07, "steps(1)")
    s("bill", (1.0, 1.05, 55, 70, 0, 0), [T("bill", 1290, 905, 80, "lit")])
    s("wallet", (1.0, 1.06, 60, 40, 0, 0), [T("wal", 1070, 120, 54, "", "opacity:.96;", True)])
    s("deadpan", (1.0, 1.05, 50, 40, 0, 0), [T("dead", 1330, 380, 110, "lit")])
    s("card", (1.0, 1.05, 55, 70, 0, 0), [T("card", 1440, 860, 68, "lit")])
    s("owner0", (1.0, 1.0, 50, 50, 0, 0), [T("stand", 60, 180, 96, "lit")])
    s("owner", (1.0, 1.05, 50, 25, 0, 0), [T("own", 50, 170, 60, "lit")])
    s("shock", (1.0, 1.09, 46, 40, 0, 0), [T("not_", 60, 160, 110, "lit", out=107.2), T("he", 1420, 420, 112, "lit big")])
    s("exit", (1.12, 1.0, 48, 50, 0, 0))
    p.shot("morning.png", *CUT["morning"], cam=(1.0, 1.06, 60, 55, 0, 0), extra='<div style="position:absolute;inset:0;background:linear-gradient(#0000 64%,#000c)"></div>', texts=[
        dict(lines=[[("Global HQ,", 114.6, "b"), ("next morning", 115.0)]], x=70, y=880, size=54, cls="lit", t=114.6), dict(lines=[[("Position: dishwasher (acting)", 116.2)]], x=70, y=952, size=40, cls="lit", t=116.2)])
    i = p.uid("l"); p.html.append(f'<div class="clip layer" id="{i}" data-start="117.6" data-duration="1.48" data-track-index="6" style="inset:0;z-index:50"><div class="in" style="background:#000"></div></div>')
    p.tw(f"#{i} .in", {"opacity": 0}, {"opacity": 1}, 118.2, .8, "power1.in")
    p.css += ".dk{color:%s!important}.hd{font-size:2.1em;font-weight:250;line-height:1.05}.fleet{text-align:center;line-height:.9}.fleet .t{font-size:.36em}" % INK
    p.write(os.path.join(K, "houda"))


def short():
    S0, S1 = 23.09, 58.62
    p = Page("houda-short", 1080, 1920, round(S1 - S0, 2), t0=S0, css=CSS, bg=PAP, title="Houda? Short")
    PH = 1400; PT = 520; TY = 150; IW = round(PH * 16 / 9)

    def s(n, left0, left1=None, k0=1.0, k1=1.0, oy=40, txt=None, size=104, ch=False, ty=None):
        a, b = CUT[n]; left1 = left0 if left1 is None else left1
        q = lambda l: -round(l / 1920 * IW)
        i = p.shot(n + ".png", a, b, box=(0, PT, 1080, PH), imgcss=f"width:{IW}px;max-width:none;height:{PH}px", keys=[(a, k0, q(left0), 0), (b, k1, q(left1), 0)], cam=(1, 1, 0, oy, 0, 0))
        if txt:
            L = [[(w[0], w[1] - .4, *w[2:]) if (n, r, c) == ("beam", 0, 0) else w for c, w in enumerate(l)] for r, l in enumerate(W[txt])]  # first word is there on frame 1
            _, h = p.words(dict(lines=L, x=70, y=ty or TY, size=size, cls="ink" + (" ch" if ch else "")), b)
            v = p.vis(a, b); j = p.uid("l")
            p.html.append(f'<div class="clip layer" id="{j}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="4" style="inset:0;z-index:9"><div class="in">{h}</div></div>')
        return i
    s("beam", 740, 770, txt="beam", size=118)
    s("team", 60, 960, txt="team2", size=132)
    s("hq", 600, 640, txt="hq2", size=80)
    s("napkin", 260, 420, txt="nap", size=128)
    a, b = CUT["phone"]
    p.shot("phone.png", a, b, box=(0, PT, 1080, PH), imgcss=f"width:{IW}px;max-width:none;height:{PH}px", cam=(1, 1, 0, 0, 0, 0), keys=[(a, 1, -640, 0), (38.4, 1.03, -670, 0), (39.6, 2.2, -2180, -1380, "power2.inOut"), (b, 2.24, -2225, -1410)])
    _, h = p.words(dict(lines=W["phone"], x=70, y=TY, size=92, cls="ink"), b); v = p.vis(a, b)
    p.html.append(f'<div class="clip layer" id="lp" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="4" style="inset:0;z-index:9"><div class="in">{h}</div></div>')
    s("waiter", 560, 530, txt="c1", size=96); s("cook", 510, 530, txt="c2s", size=84); s("guard", 640, 610, txt="c3", size=96); s("dog", 830, 850, txt="c4s", size=80)
    s("shoulder", 608, 622); s("users", 320, 600, txt="rep", size=150)
    p.html.append(f'<div class="clip layer" id="lq" data-start="28.5" data-duration="3.05" data-track-index="4" style="inset:0;z-index:9"><div class="in"><div class="cap" style="left:74px;top:210px;font-size:64px;font-weight:300;line-height:1.2">Slide 4 of 9:<br><b style="font-weight:800;color:{ORG}">my users</b></div></div></div>')
    p.css += ".hd{font-size:1.9em;font-weight:250;line-height:1.05}"
    p.write(os.path.join(K, "houda-short"))


full(); short()
