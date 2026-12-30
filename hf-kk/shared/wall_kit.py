"""One compound wall (Kannada Klub, Maga Ellidya?, Dec 30 2026).
A rough cement wall with broken glass on top runs along the bottom of the whole video. The camera walks along it: every line has its
own piece of wall, a lime-wash patch is rolled on and the letters are painted as they are sung. Pictures change by going round the end
of the wall (to their party or back to ours) or by climbing over it. Paper posters get pasted on the picture."""
from story_kit import Page
import json, math, unicodedata

# ground, letters, shade
P = dict(us=("#efeadb", "#1b3f9c", "#e8b21a"), red=("#efeadb", "#c4161c", "#141210"), them=("#f6c21c", "#c4161c", "#fff6df"), hot=("#d81f5e", "#fff7e6", "#33071a"),
         blue=("#1d49a8", "#fff7e6", "#0b1b45"), green=("#0c7a46", "#ffe14a", "#062b18"), org=("#ef6a14", "#fff7e6", "#4a1702"), blk=("#1a1816", "#ffd21f", "#c4161c"))
CSS = """.ws{position:absolute;left:0;overflow:hidden}.ws .run{position:absolute;left:0;top:78px;height:100%;background:url(assets/img/wall.jpg) repeat-x}
.ws .gl{position:absolute;left:0;top:0;height:96px;background:url(assets/img/glass.png) repeat-x;background-size:2400px 96px}
.ws .sh{position:absolute;left:0;top:96px;width:100%;height:26px;background:linear-gradient(#0008,#0000)}
.sec{position:absolute;font-family:AK;font-weight:800;line-height:1;white-space:nowrap;display:flex;justify-content:center}.bx{position:relative;padding:.09em .4em .05em}
.pt{position:absolute;inset:0;-webkit-mask:url(assets/img/paint.png);mask:url(assets/img/paint.png);-webkit-mask-size:1600px 500px;mask-size:1600px 500px}
.ro{position:relative;justify-content:center;display:flex;gap:.26em;align-items:center}
.ro span{display:block;padding:.2em .06em .1em;margin:-.2em -.06em -.1em;color:var(--k);text-shadow:.045em .045em 0 var(--s),.02em .02em 0 var(--s)}
.end{position:absolute;overflow:hidden;box-shadow:0 0 60px 20px #000a}.end div{position:absolute;inset:-4px;background:url(assets/img/wall.jpg);filter:brightness(1.12)}
.po{position:absolute;background:#f2e7c8;color:#17120d;font-family:UB,AK;text-align:center;box-shadow:0 10px 18px #0009,inset 0 0 60px #b08a4a55;padding:22px 20px 24px;line-height:1.16}
.po:before,.po:after{content:"";position:absolute;width:110px;height:34px;background:#d9c58ecc;top:-14px}.po:before{left:-36px;transform:rotate(-38deg)}.po:after{right:-36px;transform:rotate(38deg)}
.po .h{font-weight:900;color:#c4161c;letter-spacing:.01em}.po .f{overflow:hidden;margin:12px 0;border:5px solid #17120d;position:relative;background:#333}.po .f img{position:absolute}
.po .st{position:absolute;left:50%;top:44%;font-weight:900;color:#0c7a46;border:9px solid #0c7a46;border-radius:12px;padding:4px 18px;background:#f2e7c8dd;white-space:nowrap}
.big{position:absolute;left:0;right:0;text-align:center;font-family:AK;font-weight:800;font-stretch:112%;line-height:1;white-space:nowrap}
"""


def wide(t):
    """rough width of a Kannada or English word in em (Anek 800)"""
    n = 0; vir = False
    for ch in t:
        c = unicodedata.category(ch)
        if ch == "\u0ccd": vir = True; continue
        if ch in "\u0cbe\u0cc1\u0cc2\u0cc0\u0cca\u0ccb": n += .36; continue
        if c[0] == "M": continue
        if vir and "\u0c80" <= ch <= "\u0cff": n += .2; vir = False; continue
        vir = False; n += 1.03 if "\u0c80" <= ch <= "\u0cff" else .3 if ch in " ,.!?“”-'" else .56
    return n


class Wall(Page):
    def __init__(self, *a, beat=.6, b0=.05, base=236, **k):
        k["css"] = CSS + k.get("css", ""); super().__init__(*a, **k); self.B, self.B0, self.base = beat, b0, base; self.m = 0; self.off = 0

    def nn(self, t): return max(round(t - self.t0, 3), 0)

    # ---- pictures
    def pic(self, img, a, b, tin="cut", cam=(1.0, 1.08), ox=50, oy=45, pos="50% 50%", kick=0, to2=None, box=None, d=.42):
        """tin: cut | right (round the wall's end to their side) | left (back to ours) | over (climb over it). The wall end passes at the cut."""
        x, y, W, H = box or (0, 0, self.W, self.H); lead = 0 if tin == "cut" or a <= self.t0 + .02 else d / 2
        v = self.vis(a - lead, b)
        if not v: return
        i = self.uid("s"); self.m += 1; z = 2 + self.m
        self.html.append(f'<div class="clip shot" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{1 + self.m % 3}" style="left:{x}px;top:{y}px;width:{W}px;height:{H}px;z-index:{z}"><div class="in"><div class="kk" style="position:absolute;inset:0"><div class="cam" style="transform-origin:{ox}% {oy}%"><img src="assets/img/{img}" style="object-position:{pos}"></div></div></div></div>')
        end = to2[0] if to2 else b
        self.tw(f"#{i} .cam", dict(scale=cam[0]), dict(scale=cam[1]), a - lead, end - a + lead)
        if to2:
            t, s, x2, y2 = to2; self.js.append(f'tl.set("#{i} .cam",{{transformOrigin:"{x2}% {y2}%"}},{self.nn(t)});'); self.tw(f"#{i} .cam", dict(scale=s), dict(scale=s + .07), t, b - t)
        if kick: self.beats(f"#{i} .kk", dict(scale=1 + kick), dict(scale=1), a, b)
        if lead:
            f = dict(right="inset(0% 0% 0% 100%)", left="inset(0% 100% 0% 0%)", over="inset(0% 0% 100% 0%)")[tin]
            self.tw(f"#{i} .in", dict(clipPath=f), dict(clipPath="inset(0% 0% 0% 0%)"), a - lead, d, "power2.inOut")
            j = self.uid("e"); ve = self.vis(a - lead, a + lead); T = round((H if tin == "over" else W) * .085)
            st = f"left:0;top:{-T}px;width:{W}px;height:{T}px" if tin == "over" else f"left:{-T}px;top:0;width:{T}px;height:{H}px"
            if not ve: return i
            self.html.append(f'<div class="clip layer" id="{j}" data-start="{ve[0]}" data-duration="{ve[1]}" data-track-index="{self.lane()}" style="left:{x}px;top:{y}px;width:{W}px;height:{H}px;overflow:hidden;z-index:{z}"><div class="end" style="{st}"><div></div></div></div>')
            if tin == "over": self.tw(f"#{j} .end", dict(y=0), dict(y=H + T), a - lead, d, "power2.inOut")
            else:
                q = (W + T // 2, T // 2) if tin == "right" else (T // 2, W + T // 2); self.tw(f"#{j} .end", dict(x=q[0]), dict(x=q[1]), a - lead, d, "power2.inOut")
        return i

    def beats(self, sel, f, t, a, b, ease="power2.out", every=1):
        q = self.B * every; k0 = math.ceil((max(a, self.t0) - .04 - self.B0) / q); s = self.B0 + k0 * q; r = int((min(b, self.t0 + self.dur) - s) / q)
        if r < 1: return
        self.js.append(f'tl.fromTo("{sel}",{json.dumps(f)},{{...{json.dumps(t)},duration:{q:.5f},ease:"{ease}",repeat:{r - 1},immediateRender:false}},{self.nn(s)});')

    def lane(self): self.ln = getattr(self, "ln", 0) + 1; return 20 + self.ln % 60

    # ---- the wall itself: one strip for the whole video, it moves on at every line
    def strip(self, moves, lifts=(), thump=(), h=720, y=None, glass2=False):
        """moves: times when the camera walks on. lifts: (t0, t1, px) the wall comes up. thump: windows where it jumps on the beat"""
        W, H = self.W, self.H; self.sy = y if y is not None else H - self.base - 80; self.lifts = lifts; self.step = round(W * 1.12); D = self.step; tw = 2400
        self.html.append(f'<div class="clip layer" id="wl" data-start="0" data-duration="{self.dur}" data-track-index="10" style="left:0;top:{self.sy}px;width:{W}px;height:{h}px;z-index:200;overflow:visible"><div class="lf" style="position:absolute;inset:0"><div class="ws" style="width:{W}px;height:{h}px;top:0"><div class="run" style="width:{tw + D + W}px"></div><div class="gl" style="width:{tw + D + W}px"></div><div class="sh"></div></div></div></div>')
        o = 0; self.js.append(f'tl.set("#wl .run,#wl .gl",{{x:0}},0);')
        for t in moves:
            if t - .2 < self.t0 or t > self.t0 + self.dur: continue
            self.js.append(f'tl.fromTo("#wl .run,#wl .gl",{{x:{-o}}},{{x:{-o - D},duration:.4,ease:"power2.inOut",immediateRender:false}},{self.nn(t - .2)});'); o = (o + D) % tw
        self.lift("#wl .lf")
        for a, b in thump: self.beats("#wl .ws", dict(y=-16), dict(y=0), a, b)

    def lift(self, sel, a=None, b=None):
        for s, e, px in self.lifts:
            if a is not None and (e < a or s > b): continue
            self.js.append(f'tl.fromTo("{sel}",{{y:0}},{{y:{-px},duration:.3,ease:"back.out(1.3)",immediateRender:false}},{self.nn(s)});tl.fromTo("{sel}",{{y:{-px}}},{{y:0,duration:.26,ease:"power3.in",immediateRender:false}},{self.nn(e - .26)});')

    def line(self, rows, a, b, pal="us", size=108, top=None, z=210, maxw=None, first=False, last=False, thump=()):
        """rows: [[(word, time), ...], ...]. The piece of wall arrives at a, leaves at b."""
        v = self.vis(a - .2, b + .2)
        if not v: return
        W = self.W; D = self.step; i = self.uid("w"); g, k, s = P[pal]; maxw = maxw or W * .88; H = []; y = 0; R = []
        for r in rows:
            em = sum(wide(w) for w, _ in r) + .26 * (len(r) - 1); z1 = min(size, (maxw - .8 * size) / em); R.append((r, em, z1))
        ph = sum(z1 * 1.36 for _, _, z1 in R) + size * .14; top = top if top is not None else 94 + (self.base + 80 - 94 - ph) / 2
        t1 = rows[0][0][1]; q = self.uid("p"); mx = (self.n * 173) % 900
        H.append(f'<div class="pt" id="{q}" style="background:{g};-webkit-mask-position:{-mx}px {-(mx % 200)}px;mask-position:{-mx}px {-(mx % 200)}px"></div>')
        self.tw("#" + q, dict(clipPath="inset(0% 100% 0% 0%)"), dict(clipPath="inset(0% 0% 0% 0%)"), min(a + .02, t1 - .3), .32, "power1.inOut")
        for r, em, z1 in R:
            sp = []
            for w, t in r:
                j = self.uid("c"); sp.append(f'<span id="{j}">{w}</span>'); self.tw("#" + j, dict(clipPath="inset(-20% 104% -30% -4%)"), dict(clipPath="inset(-20% -8% -30% -4%)"), t - .06, .2, "power1.out")
            H.append(f'<div class="ro" style="font-size:{z1:.0f}px;height:{z1 * 1.36:.0f}px;--k:{k};--s:{s}">{"".join(sp)}</div>')
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="left:0;top:{self.sy}px;width:{W}px;height:720px;z-index:{z};overflow:visible"><div class="lf" style="position:absolute;inset:0"><div class="th" style="position:absolute;inset:0"><div class="sec" style="left:0;top:{top:.0f}px;width:{W}px;font-size:{size}px"><div class="bx">{"".join(H)}</div></div></div></div></div>')
        if not first and a - .2 >= self.t0: self.js.append(f'tl.fromTo("#{i} .sec",{{x:{D}}},{{x:0,duration:.4,ease:"power2.inOut"}},{self.nn(a - .2)});')
        if not last: self.js.append(f'tl.fromTo("#{i} .sec",{{x:0}},{{x:{-D},duration:.4,ease:"power2.inOut",immediateRender:false}},{self.nn(b - .2)});')
        self.lift(f"#{i} .lf", a, b)
        for s0, e0 in thump:
            if s0 < b and e0 > a: self.beats(f"#{i} .th", dict(y=-16), dict(y=0), max(a, s0), min(b, e0))

    def poster(self, head, sub, a, b, x, y, w=330, face=None, rot=-3, stamp=None, hs=44, ss=21, right=False):
        """face = (img, width px of the whole picture, left, top) inside the photo window"""
        v = self.vis(a, b)
        if not v: return
        i = self.uid("o"); f = ""; fh = round(w * .8)
        if face: f = f'<div class="f" style="height:{fh}px"><img src="assets/img/{face[0]}" style="width:{face[1]}px;left:{face[2]}px;top:{face[3]}px"></div>'
        st = f'<div class="st" style="font-size:{round(w * .2)}px">{stamp[0]}</div>' if stamp else ""
        side = f"right:{x}px" if right else f"left:{x}px"
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="inset:0;z-index:180"><div class="po" style="{side};top:{y}px;width:{w}px"><div class="h" style="font-size:{hs}px">{head}</div>{f}<div style="font-size:{ss}px;font-weight:600">{sub}</div>{st}</div></div>')
        self.tw(f"#{i} .po", dict(scale=1.5, opacity=0, rotation=rot - 7), dict(scale=1, opacity=1, rotation=rot), a, .2, "power3.out"); self.tw(f"#{i} .po", dict(y=0), dict(y=self.H), b - .3, .3, "power2.in")
        if stamp: self.tw(f"#{i} .st", dict(scale=3, opacity=0, xPercent=-50, rotation=-14), dict(scale=1, opacity=1, xPercent=-50, rotation=-14), stamp[1], .16, "power3.in")

    def shout(self, txt, a, b, y, size, col="#fff7e6", sh="#c4161c", rot=0, z=170):
        v = self.vis(a, b)
        if not v: return
        i = self.uid("b"); e = round(size * .05)
        self.html.append(f'<div class="clip layer" id="{i}" data-start="{v[0]}" data-duration="{v[1]}" data-track-index="{self.lane()}" style="inset:0;z-index:{z}"><div class="big" style="top:{y}px;font-size:{size}px;color:{col};text-shadow:{e}px {e}px 0 {sh},0 {e * 3}px 34px #000c">{txt}</div></div>')
        self.tw(f"#{i} .big", dict(scale=1.45, opacity=0, rotation=rot), dict(scale=1, opacity=1, rotation=rot), a, .14, "power3.out")
