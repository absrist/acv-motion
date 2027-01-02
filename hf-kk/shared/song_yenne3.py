"""Third Yenne reel (bridge + last chorus): the morning after, the promise, and 6 PM at the same table.
The gag is a factory safety board on top: "DAYS WITHOUT enne". It jumps to 1 at the promise and falls back to 0 at 6 PM."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(__file__))
from story_kit import Page
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = "D:/Kannada/Kannada Klub/22 New Year Party Set/Yenne Hodedmele/images Reel 3/"
A, B = 161.55, 194.6
CSS = """.tx{font-family:AK;font-weight:800;font-stretch:90%;line-height:1.14;color:#fff;text-align:center;width:1000px;left:40px!important;text-shadow:0 6px 0 #0009,0 0 30px #000c,0 0 8px #0009}
.tx .y{color:#ffd21f}.tx .r{color:#ff5a45}.tx .w{transform-origin:50% 90%}
.sh{position:absolute;left:0;right:0;height:760px}
.bd{position:absolute;inset:0;background:#0b7a3e;border:7px solid #fff;border-radius:22px;box-shadow:0 0 0 7px #0b7a3e,0 20px 34px #0009;display:flex;align-items:center;justify-content:space-between;padding:0 26px 0 34px;color:#fff;font-family:AK;font-weight:800;font-stretch:100%;font-size:62px;line-height:1;white-space:nowrap}
.bd .t{padding-top:10px}.bd .n{position:relative;width:118px;height:118px;background:#fff;border-radius:12px;overflow:hidden;color:#111;font-family:UB;font-weight:800;font-size:92px;box-shadow:inset 0 0 0 5px #0003}
.bd .n span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.bd .n:after{content:"";position:absolute;left:0;right:0;top:57px;height:4px;background:#0003}
"""


def sp(txt, a, b):
    """spread the words of a sung half over its time; *word* = yellow, !word! = red"""
    w = txt.split(); n = [len(x) + 2 for x in w]; T = sum(n); t = a; o = []
    for x, k in zip(w, n):
        c = "y" if x[0] == "*" else "r" if x[0] == "^" else ""
        o.append((x.lstrip("*^"), round(t, 2), c)); t += (b - a) * k / T
    return o


# picture, start, top of the words, size, rows, camera
S = [
 ("z01_bed", A, 350, 150, [sp("*ಬೆಳಿಗ್ಗೆ *ಹತ್ತು.", 162.1, 162.9)], (1.12, 1.0, 50, 45, 0, 0)),
 ("z02_lorry", 162.95, 345, 150, [sp("ತಲೆ ಮೇಲೆ ^lorry.", 163.0, 164.2)], (1.0, 1.1, 50, 45, 0, 0)),
 ("z03_wife", 165.55, 340, 118, [sp("ಹೆಂಡ್ತಿ ಕೇಳಿದ್ಲು", 165.65, 166.9), sp("*“ರಾಜ್ರು *ಎದ್ರಾ *ರೀ?”", 167.34, 168.7)], (1.06, 1.16, 72, 0, 0, 0)),
 ("z04_oath", 170.05, 335, 112, [sp("*ದೇವ್ರಾಣೆ ಇನ್ಮೇಲೆ", 170.15, 171.6), sp("ಮುಟ್ಟಲ್ಲ ಕಣೇ...", 171.86, 172.7)], (1.2, 1.13, 50, 0, 0, 0)),
 ("z05_six", 173.1, 330, 140, [sp("ಸಾಯಂಕಾಲ *ಆರು...", 173.19, 174.2)], (1.0, 1.08, 45, 65, 0, 0)),
 ("z06_table", 174.65, 340, 160, [sp("ಅದೇ *table-u!", 174.7, 175.5)], (1.14, 1.0, 50, 60, 0, 0)),
 ("z07_chair", 175.93, 1180, 160, [sp("ಅದೇ *chair-u!", 175.98, 176.9)], (1.0, 1.08, 50, 40, 0, 0)),
 ("z08_kings", 178.15, 1130, 140, [sp("ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ", 178.2, 179.9), sp("*ಎಲ್ರೂ *ರಾಜಾನೇ", 180.25, 181.4)], (1.1, 1.0, 50, 40, 0, 0)),
 ("z09_throne", 181.6, 1290, 132, [sp("ಮುರ್ದಿರೋ ^chair-u", 181.65, 183.2), sp("*ಸಿಂಹಾಸನಾನೇ", 183.6, 184.6)], (1.0, 1.1, 50, 45, 0, 0)),
 ("z10_auto", 185.15, 340, 136, [sp("ಗಾಡಿ ^ಮುಟ್ಬೇಡ", 185.2, 186.4), sp("*auto-ನೇ *ರಥಾನೇ", 186.7, 188.1)], (1.1, 1.0, 50, 55, 0, 0)),
 ("z11_end", 188.7, 340, 136, [sp("ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ", 188.75, 190.9), sp("*ಎಲ್ರೂ *ರಾಜಾನೇ!", 191.7, 193.2)], (1.0, 1.1, 60, 55, 0, 0)),
]
POP = ({"opacity": 0, "scale": .6, "y": 30}, {"opacity": 1, "scale": 1, "y": 0}, .16, "back.out(2)")
OV = {}


def build():
    F = os.path.join(K, "yenne3-short", "assets", "img")
    for f in glob.glob(SRC + "z*.png"):
        g = os.path.join(F, os.path.basename(f)[:-4] + ".jpg")
        if not os.path.exists(g): im = Image.open(f).convert("RGB"); im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS).save(g, quality=92)
    p = Page("yenne3-short", 1080, 1920, round(B - A, 3), t0=A, css=CSS, bg="#0b7a3e", title="ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ | Reel 3"); p.wordstyle = POP
    from song_naaleyinda import fit
    miss = []
    for n, (im, a, y, size, rows, cam) in enumerate(S):
        b = S[n + 1][1] if n + 1 < len(S) else B; src = im + ".jpg"
        if not os.path.exists(os.path.join(F, src)): miss.append(im); src = "z01_bed.jpg"
        o = OV.get(im, {}); y = o.get("y", y); size = min(o.get("size", size), fit(rows, 960, 480, 160)); h = len(rows) * size * 1.14
        sh = f'<div class="sh" style="top:{y + h / 2 - 380:.0f}px;background:radial-gradient(ellipse 60% 46% at 50% 50%,#0008,#0000)"></div>'
        p.shot(src, a, b, cam=cam, pos=o.get("pos", "50% 50%"), texts=[dict(x=40, y=y, size=size, lines=rows, t=a)], z=2, track=1 + n % 2, ease="power1.out", extra=sh,
               tin=None if n == 0 else ({"x": 70 * (-1) ** n, "scale": 1.13}, {"x": 0, "scale": 1}, .3, "power3.out"))
    flip = [("0", "1", 172.0), ("1", "0", 173.25)]
    num = '<span class="a">0</span><span class="b">1</span><span class="c">0</span>'
    bd = lambda q: f'<div class="bd"><div class="t">Days without ಎಣ್ಣೆ</div><div class="n">{q}</div></div>'
    box = (170, 128, 740, 160)
    p.layer(bd(num), A, 175.93, box, z=9, track=6, css="overflow:visible",
            anim=[(".b", {"yPercent": -101}, {"yPercent": 0}, 171.95, .25, "power3.out"), (".a", {"yPercent": 0}, {"yPercent": 101}, 171.95, .25, "power3.out"),
                  (".c", {"yPercent": -101}, {"yPercent": 0}, 173.25, .25, "bounce.out")])
    p.js.append('tl.to(".bd .b",{yPercent:101,duration:.25,ease:"power3.out"},%.3f);tl.to(".bd .t",{keyframes:[{x:-10,duration:.05},{x:10,duration:.06},{x:-6,duration:.06},{x:0,duration:.08}]},%.3f);' % (173.25 - A, 173.3 - A))
    p.layer(bd("<span>0</span>"), 178.15, B, box, z=9, track=7, css="overflow:visible")
    p.write(os.path.join(K, "yenne3-short")); print("length", p.dur, "missing", miss)


if __name__ == "__main__": build()
