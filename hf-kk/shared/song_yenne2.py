"""Second Yenne Short (verse 2): one long night on a cheap flash camera. Every cut is the flash going off, the orange date stamp
in the corner runs from 9 PM to 3 AM, and the line at the top names the person you'd send it to. Run from anywhere."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = 113.62, 160.9
CSS = """@font-face{font-family:NK;src:url("assets/fonts/NotoSansKannada.ttf");font-weight:100 900;font-stretch:62.5% 100%}
.tx{font-family:NK;font-weight:900;font-stretch:88%;line-height:1.16;color:#fff;text-align:center;width:960px;left:60px!important;text-shadow:0 5px 0 #0008,0 0 34px #000b}
.tx .y{color:#ffd400}.tx .r{color:#ff4b3a}.tx .w{transform-origin:50% 80%}
.sh{position:absolute;left:0;right:0;height:900px}
.fl{position:absolute;inset:0;background:#fff}
.who{position:absolute;left:50%;transform:translateX(-50%);top:0;white-space:nowrap;font-family:NK;font-weight:800;font-size:46px;line-height:1;color:#111;background:#ffd400;padding:20px 30px 14px;border-radius:6px}
"""
SEG = dict(zip("0123456789", ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg"]))
P7 = dict(a="4,0 26,0 22,5 8,5", b="29,3 29,24 24,21 24,8", c="29,28 29,50 24,45 24,31", d="4,53 26,53 22,48 8,48", e="1,28 6,31 6,45 1,50", f="1,3 6,8 6,21 1,24", g="5,26.5 9,24 21,24 25,26.5 21,29 9,29")


def stamp(txt, h=54):
    """orange seven-segment date, as cheap cameras burn it into the photo"""
    x, o = 0, []
    for c in txt:
        if c in SEG:
            for g in SEG[c]:
                pts = " ".join("%g,%s" % (float(q.split(",")[0]) + x, q.split(",")[1]) for q in P7[g].split())
                o.append('<polygon points="' + pts + '"/>')
            x += 38
        elif c == "'": o.append(f'<rect x="{x}" y="2" width="5" height="13"/>'); x += 14
        elif c == ":": o.append(f'<rect x="{x}" y="15" width="6" height="6"/><rect x="{x}" y="34" width="6" height="6"/>'); x += 16
        else: x += 24
    return f'<svg viewBox="-2 -2 {x} 58" height="{h}" style="filter:drop-shadow(0 0 5px #000c) drop-shadow(0 0 7px #ff5a00) drop-shadow(0 0 2px #ff7a1a)" fill="#ff9a2e">{"".join(o)}</svg>'


# picture, start, clock, who, words top (px), size, rows, camera
S = [
 ("y1_silent", 113.62, "21:14", "ಬಾಮೈದ", 330, 128, [[("ನಾಲ್ಕು", 113.95, "y"), ("ವರ್ಷ", 114.75, "y")], [("ಮಾತಾಡ್ದಿರೋ", 115.85)], [("ಬಾಮೈದ", 116.75)]], (1.0, 1.07, 50, 62, 0, 0)),
 ("y2_hug", 117.42, "22:37", "ಬಾಮೈದ", 300, 122, [[("ತಬ್ಕೊಂಡು", 117.49), ("ಅತ್ತು", 118.5, "y")], [("ನನ್", 119.44), ("shirt-ಏ", 119.7)], [("ಒದ್ದೆ", 120.25, "y"), ("ಮಾಡ್ದ", 120.7)]], (1.08, 1.0, 50, 60, 0, 0)),
 ("y3_ex", 121.2, "23:05", "ಕುಮಾರ", 300, 128, [[("ex-ಗೆ", 121.27, "r"), ("phone", 122.0)], [("ಮಾಡೋಕೆ", 122.9)], [("ಹೊರಟ", 123.55), ("ಕುಮಾರ", 124.15, "y")]], (1.0, 1.08, 50, 55, 0, 0)),
 ("y4_grab", 125.18, "23:06", "ಕುಮಾರ", 300, 128, [[("phone", 125.27), ("ಕಿತ್ಕೊಂಡ್ವಿ", 125.9, "r")], [("ಉಳೀತು", 127.02), ("ಸಂಸಾರ", 127.75, "y")]], (1.1, 1.0, 50, 50, 0, 0)),
 ("y5_story", 128.72, "00:48", "auto ಅಣ್ಣ", 300, 128, [[("auto", 128.79, "y"), ("ಅಣ್ಣಂಗೂ", 129.25), ("ಹೇಳ್ದ", 130.06)], [("love story", 130.55, "r")]], (1.0, 1.07, 50, 55, 0, 0)),
 ("y6_cry", 131.68, "01:20", "auto ಅಣ್ಣ", 300, 128, [[("meter-u", 131.75, "y"), ("off ಮಾಡಿ", 132.4)], [("ಅವ್ನೂ", 133.58), ("ಅತ್ತ ರೀ", 134.1, "y")]], (1.08, 1.0, 50, 45, 0, 0)),
 ("y7_shy", 135.12, "21:30", "ರವಿ", 300, 122, [[("ಕುಡಿಯೋಕ್", 135.2), ("ಮುಂಚೆ", 136.0, "y")], [("ಪಾಪ,", 137.08)], [("ಬಾಯೇ", 137.6), ("ಬಿಡಲ್ಲ", 138.2)]], (1.0, 1.07, 50, 60, 0, 0)),
 ("y8_mic", 139.42, "01:52", "ರವಿ", 300, 128, [[("ಕುಡಿದ್ಮೇಲೆ", 139.5, "y")], [("mic-ಏ", 141.08, "r"), ("ಕೊಡಲ್ಲ!", 141.7)]], (1.09, 1.0, 50, 40, 0, 0)),
 ("y12_all", 143.0, "02:10", "ಎಲ್ರೂ", 300, 128, [], (1.0, 1.08, 50, 55, 0, 0)),
 ("y11_line", 146.36, "02:31", "ಎಲ್ರೂ", 300, 128, [[("ಎಣ್ಣೆ", 146.4, "y"), ("ಹೊಡೆದ್ಮೇಲೆ", 147.0)], [("ಎಲ್ರೂ", 148.45), ("ರಾಜಾನೇ", 148.95, "y")]], (1.0, 1.09, 50, 70, 0, 0)),
 ("y9_king", 149.8, "02:33", "ಎಲ್ರೂ", 300, 128, [[("ಮುರ್ದಿರೋ", 149.85), ("chair-u", 150.7, "r")], [("ಸಿಂಹಾಸನಾನೇ", 151.8, "y")]], (1.08, 1.0, 50, 40, 0, 0)),
 ("y10_pocket", 153.35, "02:40", "ಕುಮಾರ", 300, 128, [[("ಜೇಬಲ್ಲಿ", 153.4), ("ಹತ್ತು", 154.1, "r")], [("ಮಾತಲ್ಲಿ", 155.0), ("ಕೋಟಿನೇ", 155.7, "y")]], (1.0, 1.07, 50, 50, 0, 0)),
 ("y13_sleep", 156.95, "03:15", "ಬಾಮೈದ", 300, 128, [[("ಎಣ್ಣೆ", 157.0, "y"), ("ಹೊಡೆದ್ಮೇಲೆ", 157.6)], [("ಎಲ್ರೂ", 158.78), ("ರಾಜಾನೇ!", 159.25, "y")]], (1.0, 1.06, 50, 62, 0, 0)),
]
POP = ({"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1}, .16, "back.out(2.2)")
OV = {}  # per picture: where the words may stand, set after looking at the pictures
if os.path.exists(os.path.join(K, "yenne2-short", "place.json")):
    import json; OV = json.load(open(os.path.join(K, "yenne2-short", "place.json"), encoding="utf-8"))


def build():
    p = Page("yenne2-short", 1080, 1920, round(B - A, 3), t0=A, css=CSS, bg="#000", title="ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ | Short 2")
    p.wordstyle = POP
    F = os.path.join(K, "yenne2-short", "assets", "img"); miss = []
    for n, (im, a, clk, who, y, size, rows, cam) in enumerate(S):
        b = S[n + 1][1] if n + 1 < len(S) else B; o = OV.get(im, {}); y = o.get("y", y); size = o.get("size", size)
        if not os.path.exists(os.path.join(F, im + ".jpg")): miss.append(im); src = "y1_silent.jpg"
        else: src = im + ".jpg"
        from song_naaleyinda import fit
        size = min(size, fit(rows, 930, 460, 128))
        lines = [[(w[0], w[1], w[2] if len(w) > 2 else "") for w in r] for r in rows]
        tx = [dict(x=60, y=y, size=size, lines=lines, t=a)] if rows else []
        day = "31 12 '26" if clk > "12" else "01 01 '27"
        shade = f'<div class="sh" style="top:{y - 330}px;background:radial-gradient(ellipse 62% 50% at 50% 50%,#0009,#0000)"></div>' if rows else ""
        i = p.shot(src, a, b, cam=cam, pos=o.get("pos", "50% 50%"), texts=tx, z=2, track=1 + n % 2, ease="sine.out",
                   extra=shade + f'<div style="position:absolute;left:64px;bottom:360px">{stamp(day + "  " + clk)}</div>')
        p.layer(f'<div class="who">ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ: {who}</div>', a, b, (0, 150, 1080, 90), z=6, track=3 + n % 2)
        if n: p.layer('<div class="fl"></div>', a, a + .3, (0, 0, 1080, 1920), z=9, track=5, anim=[(".fl", {"opacity": 1}, {"opacity": 0}, a, .28, "power2.out")])
    p.write(os.path.join(K, "yenne2-short")); print("length", p.dur, "missing", miss)


if __name__ == "__main__": build()
