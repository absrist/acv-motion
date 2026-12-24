"""Small builder for story lyric videos (Kannada Klub, from Dec 25 2026).

A song file describes its own shots, words, looks and transitions; this file only
turns that list into a HyperFrames page. Nothing here is a layout: no title card,
no player bar, no fixed text place. See "Unique Videos Plan.md".

shot(): one picture on screen from t0 to t1.
  cam   = (scale0, scale1, originX%, originY%, dx, dy)  slow camera move
  tin   = a transition name from TIN, or a dict of gsap 'from' values + clip
  texts = words(...) items, inCam=True sticks them to the picture
"""
import html, json, os

FONT = """@font-face{font-family:"AK";src:url("assets/fonts/AnekKannada.ttf");font-weight:100 800;font-stretch:75% 125%}
@font-face{font-family:"UB";src:url("assets/fonts/Unbounded.ttf");font-weight:200 900}
"""

BASE = """*{margin:0;padding:0;box-sizing:border-box}html,body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:%(bg)s}
#root{position:relative;width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:%(bg)s}
.shot,.layer{position:absolute;overflow:hidden}.shot .in,.shot .cam,.layer .in{position:absolute;inset:0}.shot .in{overflow:hidden}
.cam img{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.tx{position:absolute;white-space:nowrap}.tx .w{display:inline-block;white-space:pre}
"""


def star(n=5, r0=1.0, r1=.42, cx=50, cy=50, s=1.0, rot=-90, pts=None):
    import math
    P = []
    for i in range(n * 2):
        r = (r0 if i % 2 == 0 else r1) * 50 * s
        a = math.radians(rot + i * 180 / n)
        P.append(f"{cx + r * math.cos(a):.2f}% {cy + r * math.sin(a) * 4 / 3:.2f}%")
    return "polygon(" + ",".join(P) + ")"


def heart(s=1.0, n=40, cx=50, cy=50):
    import math
    P = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        P.append(f"{cx + x * 2.2 * s:.2f}% {cy - (y + 2) * 2.9 * s:.2f}%")
    return "polygon(" + ",".join(P) + ")"


class Page:
    def __init__(self, name, W, H, dur, t0=0.0, css="", bg="#000", title=""):
        self.name, self.W, self.H, self.dur, self.t0 = name, W, H, dur, t0
        self.css, self.bg, self.title = css, bg, title
        self.html, self.js, self.n = [], [], 0

    # ---- helpers
    def vis(self, a, b):
        """clip a time window to this page; returns local (start, duration) or None"""
        s, e = max(a - self.t0, 0), min(b - self.t0, self.dur)
        return (round(s, 3), round(e - s, 3)) if e - s > 0.04 else None

    def uid(self, p):
        self.n += 1
        return f"{p}{self.n}"

    def tw(self, sel, frm, to, at, dur, ease="none"):
        at = round(at - self.t0, 3)
        if at < 0:  # already running when a Short starts: join it half way or land at once
            if at + dur <= 0.02:
                self.js.append(f'tl.set("{sel}",{json.dumps(to)},0);')
                return
        self.js.append(f'tl.fromTo("{sel}",{json.dumps(frm)},{{...{json.dumps(to)},duration:{dur:.3f},ease:"{ease}"}},{max(at, 0):.3f});')

    # ---- words
    def words(self, spec, host_t1):
        """spec: dict(x,y,size,css,lines=[[(word,t,'b'|'')...]...],end,style)"""
        i = self.uid("x")
        out = []
        for ln in spec["lines"]:
            row = []
            for w in ln:
                txt, t = w[0], w[1]
                bold = len(w) > 2 and w[2]
                j = self.uid("w")
                row.append(f'<span class="w{" " + bold if bold else ""}" id="{j}">{html.escape(txt)}</span>')
                st = spec.get("style", self.wordstyle)
                f, to, d, e = st
                self.tw("#" + j, f, to, t - spec.get("lead", .06), d, e)
            out.append(" ".join(row))
        if spec.get("out"):
            self.tw("#" + i, {"opacity": 1}, {"opacity": 0}, spec["out"], .35)
        body = "<br>".join(out)
        pos = f'left:{spec["x"]}px;top:{spec["y"]}px;font-size:{spec["size"]}px;'
        return i, f'<div class="tx {spec.get("cls", "")}" id="{i}" style="{pos}{spec.get("css", "")}">{body}</div>'

    wordstyle = ({"opacity": 0, "y": 14, "filter": "blur(8px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)"}, .28, "power2.out")

    # ---- a shot
    def shot(self, img, a, b, cam=(1.0, 1.06, 50, 50, 0, 0), box=None, pos="50% 50%", tin=None, texts=(), extra="",
             z=1, track=1, imgcss="", ease="none", keys=None):
        v = self.vis(a, b)
        if not v:
            return None
        i = self.uid("s")
        x, y, w, h = box or (0, 0, self.W, self.H)
        s0, s1, ox, oy, dx, dy = cam
        inn, over = [], []
        for t in texts:
            if t.get("t", a) > self.t0 + self.dur:
                continue
            _, h_ = self.words(t, b)
            (inn if t.get("cam") else over).append(h_)
        im = f'<img src="assets/img/{img}" style="object-position:{pos};{imgcss}">' if img else ""
        self.html.append(
            f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{track}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}"><div class="in"><div class="cam" '
            f'style="transform-origin:{ox}% {oy}%">{im}{"".join(inn)}</div>{extra}{"".join(over)}</div></div>')
        cs = f"#{i} .cam"
        if keys:  # list of (time, scale, x, y, ease)
            k0 = keys[0]
            self.js.append(f'tl.set("{cs}",{{scale:{k0[1]},x:{k0[2]},y:{k0[3]}}},{max(k0[0] - self.t0, 0):.3f});')
            for p, q in zip(keys, keys[1:]):
                self.tw(cs, dict(scale=p[1], x=p[2], y=p[3]), dict(scale=q[1], x=q[2], y=q[3]), p[0], q[0] - p[0], q[4] if len(q) > 4 else "none")
        else:
            self.tw(cs, dict(scale=s0, x=0, y=0), dict(scale=s1, x=dx, y=dy), a, b - a, ease)
        if tin and a >= self.t0:
            f, to, d, e = tin
            self.tw(f"#{i} .in", f, to, a, d, e)
        return i

    # ---- free layer (titles, frames, stamps)
    def layer(self, inner, a, b, box, z=20, track=5, css="", anim=()):
        v = self.vis(a, b)
        if not v:
            return None
        i = self.uid("l")
        x, y, w, h = box
        self.html.append(
            f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{track}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z};{css}"><div class="in">{inner}</div></div>')
        for sel, f, to, at, d, e in anim:
            self.tw(f"#{i} {sel}", f, to, at, d, e)
        return i

    def write(self, folder, tail=""):
        aud = (f'<audio id="song" class="clip" src="assets/song.mp3" data-start="0" data-duration="{self.dur}" '
               f'data-track-index="0" data-volume="1"' + (f' data-media-start="{self.t0}"' if self.t0 else "") + "></audio>")
        doc = f"""<!doctype html>
<html lang="kn"><head><meta charset="UTF-8"><title>{html.escape(self.title)}</title>
<meta name="viewport" content="width={self.W}, height={self.H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{FONT}{BASE % dict(W=self.W, H=self.H, bg=self.bg)}{self.css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.dur}" data-width="{self.W}" data-height="{self.H}">
{aud}
{chr(10).join(self.html)}
</div>
<script>
const tl=gsap.timeline({{paused:true}});
{chr(10).join(self.js)}
{tail}
window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;
</script></body></html>"""
        with open(os.path.join(folder, "index.html"), "w", encoding="utf-8") as f:
            f.write(doc)
        print(folder, len(self.html), "elements,", len(self.js), "moves")
