"""ACVIO kit: facts, photos and statements on a newspaper page that moves slowly (HyperFrames, Look V1).

User, 2026-12-19 (Veerappan): "Lets use the newspaper approach for showing the facts, images, statements (exactly like
how the ChatGPT has given)" and "We use newspaper like that but with some motion of the paper, slow zoom or slow turns
whichever is suitable". ChatGPT's frame: an old newsprint page on a dark desk, unreadable columns, one big halftone
photo in the middle with a short typed caption in a black tag over its lower edge.

    import sys; sys.path.insert(0, "<...>/motion/_kit"); import acv_news as N
    N.build([
        dict(kind="photo", photo="road.png", caption="The release after 108 days", motion="push", dur=7),
        dict(kind="quote", kicker="...", quote="a shirt and a dhoti", who="...", fn=3, motion="turn", dur=7),
        dict(kind="fact", text="8 July 1999. ... <hl>No guard was posted.</hl>", src="...", fn=4, motion="push", dur=7),
    ], out_dir, title="...")

kind  "photo": the photo halftoned as newsprint (dots, printed through the paper), caption = one short line.
      "quote": a statement in large serif type, kicker line above (small caps, red), who said it + footnote below.
      "fact":  a short typed paragraph; the part in <hl>...</hl> gets an amber marker swipe; source line + footnote.
motion "push" (slow push-in towards the photo or text, the page turning a degree) or "turn" (the page turns slowly
      in 3D towards the camera, as if picked up); every page also comes into focus in its first second.

Honest by design: there is no masthead, no real paper's name or look, and no invented articles. The body columns are
unreadable bars; the only readable words are ours, from the research doc, with a source number. Real archive clippings
go in as photos (kind "photo") with their own source number.

Textures: the user's Resource Boy packs on E:\\Overlays (crumpled paper 03 = the newsprint, 88 = the dark desk),
royalty-free but not to be shared on their own, so they are made into assets/media/news_*.jpg on each machine (the
motion sync leaves those files out). On the Mac: copy the two files into ~/Documents/ACV-CLAUDE-Tools/overlays/.
"""
import math, os, random, re
import numpy as np
from PIL import Image, ImageFilter

import acv_cards

KIT = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.join(KIT, "look-v1")
PACK = os.environ.get("ACV_OVERLAYS") or (r"E:/Overlays" if os.name == "nt" else os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/overlays"))
PAPER_SRC = os.path.join(PACK, "Resource Boy - Crumpled Paper Textures", "03.jpg")
DESK_SRC = os.path.join(PACK, "Resource Boy - Crumpled Paper Textures", "88.jpg")

PW, PH = 1500, 1000          # the page, px
INK = "#1e1b17"
RED = "#b8392f"              # ChatGPT palette "danger" (#C9433D), a little darker on paper
AMBER = "244,163,64"         # ChatGPT palette route amber, the marker


# ---------------- textures and the halftone photo (made once per project) ----------------
def paper_texture(out_jpg, w=PW, h=PH):
    """Newsprint: the light-crease paper turned landscape, toned warm grey, a little darker and yellower at the edges."""
    im = Image.open(PAPER_SRC).convert("L").rotate(90, expand=True)
    im = im.resize((w * 2, int(im.height * w * 2 / im.width)), Image.LANCZOS).crop((0, 0, w * 2, h * 2)).resize((w, h), Image.LANCZOS)
    g = np.asarray(im).astype(np.float32) / 255
    shade = (g - g.mean()) * 1.7
    base = np.array([219, 210, 190], np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)).astype(np.float32)
    age = np.clip(1 - e / 90, 0, 1) ** 2                          # aged edges
    out = base * (1 + shade[..., None]) * (1 - 0.10 * age[..., None]) - np.array([0, 6, 18], np.float32) * age[..., None]
    rng = np.random.default_rng(3)
    out += rng.normal(0, 2.2, out.shape[:2])[..., None]           # paper fibre
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_jpg, quality=92)


def desk_texture(out_jpg):
    """Dark desk under the page: the dark crumpled paper, soft and a touch of the film's deep forest green."""
    im = Image.open(DESK_SRC).convert("L").rotate(90, expand=True)
    im = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS).crop((0, 0, 1920, 1080)).filter(ImageFilter.GaussianBlur(2.2))
    g = np.asarray(im).astype(np.float32) / 255
    g = (g - g.min()) / max(1e-6, g.max() - g.min())
    out = np.array([9, 14, 13], np.float32) + g[..., None] * np.array([26, 34, 31], np.float32)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_jpg, quality=90)


def halftone(src, out_png, w, h, cell=4.4, angle=45.0, ss=3, focus=(0.5, 0.5)):
    """A newspaper photo: grey levels as round ink dots on a 45 degree screen, ink only (white = paper), so it prints
    through the paper's tone and creases (mix-blend multiply). w x h = the photo's size on the page; it is made at 2x."""
    W, H = w * 2, h * 2
    im = Image.open(src).convert("L")
    s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x0 = int((im.width - W) * focus[0]); y0 = int((im.height - H) * focus[1])
    im = im.crop((x0, y0, x0 + W, y0 + H))
    g = np.asarray(im).astype(np.float32) / 255
    lo, hi = np.percentile(g, 1.5), np.percentile(g, 98.5)          # newsprint: crushed blacks, no pure white
    g = np.clip((g - lo) / max(1e-6, hi - lo), 0, 1) * 0.86 + 0.07
    dark = 1 - g
    S = ss; c = cell * 2 * S
    big = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).resize((W * S, H * S), Image.BILINEAR)).astype(np.float32) / 255
    big = np.asarray(Image.fromarray((big * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(c * 0.35))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    a = math.radians(angle)
    u = (xx * math.cos(a) + yy * math.sin(a)) / c; v = (-xx * math.sin(a) + yy * math.cos(a)) / c
    du = u - np.floor(u) - 0.5; dv = v - np.floor(v) - 0.5
    d = np.sqrt(du * du + dv * dv)
    r = np.sqrt(big) * 0.74
    ink = np.clip((r - d) * c * 0.9 + 0.5, 0, 1)                    # soft edge = antialiased dot
    ink = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    out = 255 - ink[..., None] * (255 - np.array([30, 27, 24], np.float32))
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_png)


# ---------------- unreadable body text ----------------
def _greek(x, y, w, n, rnd, size=7, gap=15.5, ends=True, cls="gk"):
    """n lines of 'words' (small rounded bars) in a column; paragraph ends now and then."""
    out = []
    for i in range(n):
        lw = w if not (ends and rnd.random() < 0.13) else w * rnd.uniform(0.35, 0.8)
        cx = 0.0
        while cx < lw - 12:
            ww = min(rnd.uniform(14, 64), lw - cx)
            out.append(f'<rect x="{x + cx:.1f}" y="{y + i * gap:.1f}" width="{ww:.1f}" height="{size}" rx="2"/>')
            cx += ww + rnd.uniform(5, 9)
    return f'<g class="{cls}">' + "".join(out) + "</g>"


def _page_svg(kind, rnd):
    """The page's printed rules (the text around the content is HTML, see _columns)."""
    L, M0, M1 = 64, 404, 1096
    g = [f'<line x1="{L}" y1="52" x2="{PW - L}" y2="52" class="rule thick"/>',
         f'<line x1="{L}" y1="60" x2="{PW - L}" y2="60" class="rule"/>',
         f'<line x1="{L}" y1="164" x2="{PW - L}" y2="164" class="rule"/>',
         f'<line x1="{M0 - 20}" y1="186" x2="{M0 - 20}" y2="{PH - 40}" class="rule"/>',
         f'<line x1="{M1 + 20}" y1="186" x2="{M1 + 20}" y2="{PH - 40}" class="rule"/>']
    return f'<svg class="furn" width="{PW}" height="{PH}" viewBox="0 0 {PW} {PH}">' + "".join(g) + "</svg>"


FILLER = ("The forest roads were quiet that week and the villages along them kept their lamps low. Reports from the "
          "towns at the edge of the hills spoke of searches, of messages carried in and out, of families waiting for word. ") * 40


def _columns(kind, filler, rnd, head):
    """Small print around the content, out of focus (unreadable at this blur; our own text, never an invented article).
    Each column starts at a different place in the filler so no two look alike."""
    filler = re.sub(r"[*_#`>|\u2192\u2713\u2190]+", " ", filler)       # no markdown or arrows in the print
    words = filler.split()

    def chunk(n):
        k = rnd.randrange(0, max(1, len(words) - n)); return " ".join(words[k:k + n])
    L, M0, M1, R0 = 64, 404, 1096, 1136
    out = [f'<div class="nhead">{head or chunk(14)}</div>',
           f'<div class="ncol" style="left:{L}px;top:188px;width:300px;height:{PH - 230}px">{chunk(900)}</div>',
           f'<div class="ncol" style="left:{R0}px;top:188px;width:300px;height:{PH - 230}px">{chunk(900)}</div>']
    if kind == "photo":
        out += [f'<div class="ncol" style="left:{M0}px;top:790px;width:330px;height:{PH - 830}px">{chunk(300)}</div>',
                f'<div class="ncol" style="left:{M0 + 362}px;top:790px;width:330px;height:{PH - 830}px">{chunk(300)}</div>']
    else:
        out += [f'<div class="ncol" style="left:{M0}px;top:188px;width:{M1 - M0}px;height:72px">{chunk(200)}</div>',
                f'<div class="ncol" style="left:{M0}px;top:862px;width:{M1 - M0}px;height:{PH - 902}px">{chunk(300)}</div>']
    return "".join(out)


CSS = f"""
.nscene {{ position: absolute; inset: 0; overflow: hidden; background: #0a0f0e; }}
.ndesk {{ position: absolute; inset: -40px; background: url("assets/media/news_desk.jpg") center/cover; }}
.nstage {{ position: absolute; inset: 0; perspective: 2300px; perspective-origin: 50% 46%; }}
.npage {{ position: absolute; left: {(1920 - PW) / 2:.0f}px; top: {(1080 - PH) / 2 + 6:.0f}px; width: {PW}px; height: {PH}px;
          transform-style: preserve-3d; will-change: transform, filter; }}
.nsheet {{ position: absolute; inset: 0; background: url("assets/media/news_paper.jpg") center/cover;
          box-shadow: 0 2px 3px rgba(0,0,0,.5), 0 28px 70px rgba(0,0,0,.75); filter: url(#torn); }}
.furn {{ position: absolute; left: 0; top: 0; }}
.furn .rule {{ stroke: {INK}; stroke-width: 1.4; opacity: .62; }}
.furn .rule.thick {{ stroke-width: 3.2; opacity: .7; }}
.ncol {{ position: absolute; overflow: hidden; font-family: "Fraunces"; font-weight: 400; font-size: 13.5px; line-height: 17.2px;
         color: #2a2620; text-align: justify; hyphens: auto; filter: blur(2.15px); opacity: .76; }}
.nhead {{ position: absolute; left: 64px; top: 70px; width: {PW - 128}px; height: 92px; overflow: hidden; text-align: center;
          font-family: "Fraunces"; font-weight: 800; font-size: 44px; line-height: 46px; color: #1f1c18; filter: blur(8.5px); opacity: .72; }}
.nphoto {{ position: absolute; left: 404px; top: 190px; width: 692px; height: 540px; mix-blend-mode: multiply;
          outline: 2px solid rgba(30,27,23,.8); outline-offset: 5px; }}
.nphoto img {{ width: 100%; height: 100%; display: block; }}
.ncap {{ position: absolute; left: 750px; top: 712px; width: 0; }}
.ncap .tag .t {{ font-size: 30px; }}
.nkick {{ position: absolute; left: 404px; top: 300px; width: 692px; font-family: "Special Elite"; font-size: 25px; line-height: 1.45;
          letter-spacing: .06em; color: {RED}; text-transform: uppercase; }}
.nquote {{ position: absolute; left: 404px; top: 420px; width: 692px; font-family: "Fraunces"; font-style: italic; font-weight: 600;
          font-size: 92px; line-height: 1.04; color: {INK}; text-shadow: 0 0 1px rgba(30,27,23,.5); }}
.nquote::before {{ content: "\\201C"; position: absolute; left: -64px; top: -26px; font-style: normal; font-weight: 800; font-size: 150px; color: {RED}; }}
.nwho {{ position: absolute; left: 404px; top: 700px; width: 692px; font-family: "Courier Prime"; font-size: 25px; line-height: 1.45; color: #3a352d; }}
.ntext {{ position: absolute; left: 404px; top: 330px; width: 692px; font-family: "Fraunces"; font-weight: 500; font-size: 46px; line-height: 1.38;
          color: {INK}; text-shadow: 0 0 1px rgba(30,27,23,.45); }}
.ntext .hl {{ background-image: linear-gradient(100deg, rgba({AMBER},0) 0%, rgba({AMBER},.62) 2%, rgba({AMBER},.55) 98%, rgba({AMBER},0) 100%);
             background-repeat: no-repeat; background-size: 0% 82%; background-position: 0 62%; mix-blend-mode: multiply;
             -webkit-box-decoration-break: clone; box-decoration-break: clone; padding: 0 4px; }}
.nsrc {{ position: absolute; left: 404px; top: 760px; width: 692px; font-family: "Courier Prime"; font-size: 24px; color: #3a352d; }}
.nfn {{ font-family: "Courier Prime"; font-weight: 700; font-size: 26px; vertical-align: top; position: relative; top: .1em; color: {RED}; margin-left: 10px; font-style: normal; }}
.nlight {{ position: absolute; inset: 0; pointer-events: none; mix-blend-mode: multiply;
          background: radial-gradient(ellipse 70% 80% at 38% 30%, rgba(255,250,240,0) 0%, rgba(40,32,22,.10) 55%, rgba(14,10,6,.42) 100%); }}
.nwarm {{ position: absolute; inset: 0; pointer-events: none; mix-blend-mode: soft-light;
          background: radial-gradient(ellipse 60% 60% at 40% 32%, rgba(255,214,160,.32), rgba(255,214,160,0) 70%); }}
.nvig {{ position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 48%, rgba(0,0,0,.62) 100%); }}
#root .grain {{ opacity: .17; }}   /* user, 2026-12-19: "add a bit of grain" (Look V1 is .12; Frame Rules: 15-18% at most) */
.nblack {{ position: absolute; inset: 0; background: #000; pointer-events: none; }}
"""


def _hl(text):
    return re.sub(r"<hl>(.*?)</hl>", r'<span class="hl">\1</span>', text)


def unreadable(text, seed=7):
    """the columns' words, mixed up so nothing can be read if someone pauses (2026-12-22: the blur alone was not enough, and the
    film's research notes, with people's names, could be made out). Names, numbers and quotes go; the rest is shuffled."""
    raw = re.findall(r"[A-Za-z']+", re.sub(r"[*_#`>|]+", " ", text))
    caps = {w.lower() for w in raw if w[0].isupper()}
    words = [w for w in raw if w.isalpha() and w.islower() and 2 <= len(w) <= 11 and w not in caps and w not in ("accounts", "account", "differ", "narration")]
    words = words if len(words) >= 80 else [w.lower() for w in re.findall(r"[A-Za-z]{2,11}", FILLER)]
    rnd = random.Random(seed); rnd.shuffle(words)
    out, i = [], 0
    while i < len(words):
        n = rnd.randint(8, 17); s = words[i:i + n]; i += n; out.append(" ".join(s).capitalize() + ".")
    return " ".join(out)


def build(pages, out_dir, title="", fps=24, seed=7, filler=None):
    """pages: list of dicts (see the module doc). Writes out_dir/index.html; returns (path, total seconds).
    filler = text for the out-of-focus columns (pass the film's own research text); a page may set "head"."""
    acv_cards._copy_kit(out_dir)
    media = os.path.join(out_dir, "assets", "media")
    if not os.path.exists(os.path.join(media, "news_paper.jpg")):
        paper_texture(os.path.join(media, "news_paper.jpg"))
    if not os.path.exists(os.path.join(media, "news_desk.jpg")):
        desk_texture(os.path.join(media, "news_desk.jpg"))
    css = open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read() + CSS
    svgdefs = open(os.path.join(LOOK, "look_v1_defs.svg"), encoding="utf-8").read()
    scenes, js = [], []
    t0 = 0.0
    for i, p in enumerate(pages):
        sid = f"n{i}"; dur = float(p.get("dur", 7.0)); rnd = random.Random(seed + i * 101)
        kind = p["kind"]
        inner = [_page_svg(kind, rnd), _columns(kind, unreadable(filler or FILLER, seed), rnd, p.get("head"))]
        focus = "50% 44%"
        if kind == "photo":
            hp = f"news_photo_{i}.png"
            if not os.path.exists(os.path.join(media, hp)) or p.get("remake"):
                halftone(p["photo"], os.path.join(media, hp), 692, 540, focus=p.get("crop", (0.5, 0.5)))
            inner.append(f'<div class="nphoto"><img src="assets/media/{hp}"></div>')
            inner.append(f'<div class="ncap" id="{sid}c"><div class="tag ctr"><div class="row"><div class="edge"></div>'
                         f'<span class="t">{p["caption"]}</span></div></div></div>')
            focus = "50% 46%"
        elif kind == "quote":
            fn = f'<span class="nfn">{p["fn"]}</span>' if p.get("fn") else ""
            inner.append(f'<div class="nkick">{p.get("kicker", "")}</div>')
            inner.append(f'<div class="nquote" id="{sid}q">{p["quote"]}&rdquo;{fn}</div>')
            inner.append(f'<div class="nwho">{p.get("who", "")}</div>')
            focus = "50% 52%"
        else:
            fn = f'<span class="nfn">{p["fn"]}</span>' if p.get("fn") else ""
            inner.append(f'<div class="ntext" id="{sid}t">{_hl(p["text"])}{fn}</div>')
            if p.get("src"):
                inner.append(f'<div class="nsrc">{p["src"]}</div>')
            focus = "50% 50%"
        inner += ['<div class="nwarm"></div>', '<div class="nlight"></div>']
        page = (f'<div class="npage" id="{sid}p" style="transform-origin:{focus}"><div class="nsheet"></div>'
                + "".join(inner) + "</div>")
        scenes.append(f'<div id="{sid}" class="scene clip nscene" data-start="{t0:.4f}" data-duration="{dur:.4f}" data-track-index="1">'
                      f'<div class="ndesk" id="{sid}d"></div><div class="nstage">{page}</div>'
                      f'<div class="nvig"></div><div class="grain" id="{sid}g"></div><div class="nblack" id="{sid}b"></div></div>')
        # motion: the camera finds focus in the first second; the page moves the whole time, eased at both ends
        js.append(f'tl.fromTo("#{sid}b", {{opacity: 1}}, {{opacity: 0, duration: 0.6, ease: "power1.out"}}, {t0:.4f});')
        js.append(f'tl.fromTo("#{sid}p", {{filter: "blur(5px)"}}, {{filter: "blur(0px)", duration: 1.1, ease: "power2.out"}}, {t0 + 0.1:.4f});')
        if p.get("motion", "push") == "turn":
            js.append(f'tl.fromTo("#{sid}p", {{rotationY: -15, rotationX: 8, rotationZ: -3.2, scale: 0.93, x: 70, y: 18, force3D: true}}, '
                      f'{{rotationY: -4, rotationX: 3, rotationZ: -1.6, scale: 1.0, x: 0, y: 0, duration: {dur:.3f}, ease: "sine.inOut"}}, {t0:.4f});')
        else:
            js.append(f'tl.fromTo("#{sid}p", {{scale: 1.0, rotationZ: -2.6, x: 0, y: 0, force3D: true}}, '
                      f'{{scale: 1.10, rotationZ: -1.5, x: -14, y: -8, duration: {dur:.3f}, ease: "sine.inOut"}}, {t0:.4f});')
        js.append(f'tl.fromTo("#{sid}d", {{x: 0, y: 0, scale: 1.0}}, {{x: -18, y: -8, scale: 1.04, duration: {dur:.3f}, ease: "sine.inOut"}}, {t0:.4f});')
        if kind == "photo":
            js.append(f'tl.fromTo("#{sid}c", {{opacity: 0}}, {{opacity: 1, duration: 0.6, ease: "power1.out"}}, {t0 + 1.6:.4f});')
        if kind == "fact":
            js.append(f'tl.to("#{sid}t .hl", {{backgroundSize: "100% 82%", duration: 1.1, ease: "power2.inOut"}}, {t0 + p.get("hl_at", 2.2):.4f});')
        js.append(f'tl.to("#{sid}b", {{opacity: 1, duration: 0.5, ease: "power1.in"}}, {t0 + dur - 0.5:.4f});')
        n = int(round(dur * fps))
        js.append(f'for (let f = 0; f < {n}; f += 2) {{ tl.set("#{sid}g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, {t0:.4f} + f/{fps}); }}')
        t0 += dur
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<!-- {title} -->
<style>{css}</style>
</head>
<body>
{svgdefs}
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{t0:.4f}" data-layout-allow-overlap>
{chr(10).join(scenes)}
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script>
  window.__timelines = window.__timelines || {{}};
  let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + j for j in js)}
  tl.set({{}}, {{}}, {t0:.4f});
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(html)
    return os.path.join(out_dir, "index.html"), t0
