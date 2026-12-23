"""Build a Kannada Klub HyperFrames lyric video page from plan.json + lyrics.json.

Usage: python build_lyric.py <song_dir>                 -> <song_dir>/index.html (16:9)
       python build_lyric.py <song_dir> --short <out_dir> -> vertical 9:16 Short of plan["short"]
"""
import html, json, math, os, shutil, sys

W, H = 1920, 1080

# ---------------------------------------------------------------- doodles
def P(d, c, w=6, cls="d"):
    return f'<path class="{cls}" d="{d}" style="stroke:{c};stroke-width:{w}"/>'

def FP(d, c, op=1):
    return f'<path class="f" d="{d}" style="fill:{c};opacity:{op}"/>'

def C(x, y, r, c, w=6):
    return f'<circle class="d" cx="{x}" cy="{y}" r="{r}" style="stroke:{c};stroke-width:{w}"/>'

def FC(x, y, r, c):
    return f'<circle class="f" cx="{x}" cy="{y}" r="{r}" style="fill:{c}"/>'

def T(x, y, s, size, c, font="Noto Serif Kannada", weight=700, anchor="middle"):
    return (f'<text class="f" x="{x}" y="{y}" text-anchor="{anchor}" style="fill:{c};font-family:\'{font}\';'
            f'font-size:{size}px;font-weight:{weight}">{html.escape(s)}</text>')

def star(x, y, r):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append(f"{x + rr * math.cos(a):.1f} {y + rr * math.sin(a):.1f}")
    return "M " + " L ".join(pts) + " Z"

def heart(x, y, s):
    return (f"M {x} {y + 22*s} C {x - 10*s} {y + 4*s}, {x - 40*s} {y + 4*s}, {x - 40*s} {y - 18*s} "
            f"C {x - 40*s} {y - 38*s}, {x - 12*s} {y - 42*s}, {x} {y - 22*s} "
            f"C {x + 12*s} {y - 42*s}, {x + 40*s} {y - 38*s}, {x + 40*s} {y - 18*s} "
            f"C {x + 40*s} {y + 4*s}, {x + 10*s} {y + 4*s}, {x} {y + 22*s} Z")

def glint(x, y, r):
    return f"M {x} {y - r} L {x} {y + r} M {x - r} {y} L {x + r} {y} M {x - r*.45} {y - r*.45} L {x + r*.45} {y + r*.45} M {x + r*.45} {y - r*.45} L {x - r*.45} {y + r*.45}"

def drop(x, y, s):
    return f"M {x} {y - 16*s} C {x + 9*s} {y - 2*s}, {x + 11*s} {y + 7*s}, {x} {y + 13*s} C {x - 11*s} {y + 7*s}, {x - 9*s} {y - 2*s}, {x} {y - 16*s} Z"

CREAM, SAFF, SKY, GOLD, ROSE, PINK, GREEN, RED, TURM, INK = "#fff4dc", "#ffbf5e", "#9fd3e8", "#ffd76a", "#ff5a6e", "#ffd6e0", "#1f8f4e", "#c8243a", "#ffc531", "#24345a"

def d_rainbow(o):
    w = o.get("w", 570) / 2
    out = ""
    for i, c in enumerate(o.get("colors", [SAFF, CREAM, SKY])):
        k = w - 32 * i
        out += P(f"M {-k} 0 C {-k + 20} {-k * 1.06}, {k - 30} {-k * 1.09}, {k} 0", c, 9)
    return out, {"draw": 1.6, "stagger": 0.25}

def d_crown(o):
    c = o.get("c", GOLD)
    return P("M -39 22 L -29 -14 L -11 10 L 1 -22 L 13 10 L 31 -14 L 39 22 Z", c, 6) + FC(1, -27, 5, c), {"draw": 0.7}

def d_sun(o):
    c = o.get("c", GOLD)
    rays = " ".join(f"M {58*math.cos(a):.0f} {58*math.sin(a):.0f} L {84*math.cos(a):.0f} {84*math.sin(a):.0f}" for a in [k * math.pi / 4 for k in range(8)])
    return C(0, 0, 44, c) + P(rays, c, 6), {"draw": 1.0, "stagger": 0.1}

def d_birds(o):
    c = o.get("c", CREAM)
    out = ""
    for (x, y, s) in o.get("pts", [(0, 0, 1), (90, -50, .8), (-90, -40, .7)]):
        out += P(f"M {x - 36*s} {y} q {18*s} {-20*s} {36*s} 0 q {18*s} {-20*s} {36*s} 0", c, 5)
    return out, {"draw": 0.6, "stagger": 0.2}

def d_stars(o):
    c = o.get("c", CREAM)
    return "".join(P(star(x, y, r), c, 4) for (x, y, r) in o.get("pts", [(0, 0, 16), (330, -30, 11)])), {"draw": 0.5, "stagger": 0.2}

def d_footprints(o):
    c = o.get("c", CREAM)
    n, step = o.get("n", 7), o.get("step", 70)
    out = ""
    for i in range(n):
        y = -14 if i % 2 else 14
        out += f'<ellipse class="f" cx="{i*step}" cy="{y}" rx="13" ry="9" style="fill:{c};opacity:.85"/>'
        out += f'<circle class="f" cx="{i*step + 17}" cy="{y - 4}" r="3.5" style="fill:{c};opacity:.85"/><circle class="f" cx="{i*step + 18}" cy="{y + 4}" r="3" style="fill:{c};opacity:.85"/>'
    return out, {"fstagger": 0.09, "fat": 0.1}

def d_howdah(o):
    g, r = GOLD, "#e0503c"
    tass = "".join(P(f"M {x} 4 L {x} 26", g, 4) + FC(x, 30, 5, r) for x in (-60, -30, 0, 30, 60))
    return (P("M -66 0 Q -66 -74 0 -84 Q 66 -74 66 0", g, 7) + P("M -78 0 L 78 0", g, 7) +
            P("M -40 -10 Q -40 -50 0 -58 Q 40 -50 40 -10", r, 5) + P("M 0 -84 L 0 -122 L 30 -110 L 0 -98", g, 5) + tass), {"draw": 1.0, "stagger": 0.12}

def d_stitch(o):
    c = o.get("c", GOLD)
    xs = range(-60, 61, 30)
    return P("M -80 0 L 80 0", c, 4) + "".join(P(f"M {x - 9} -9 L {x + 9} 9 M {x + 9} -9 L {x - 9} 9", c, 5) for x in xs), {"draw": 0.5, "stagger": 0.12}

def d_chappal(o):
    c, t = o.get("c", CREAM), o.get("t", GOLD)
    sole = "M 0 -95 Q 42 -95 44 -40 Q 46 10 34 50 Q 26 95 0 95 Q -26 95 -32 50 Q -40 5 -38 -40 Q -36 -95 0 -95 Z"
    strap = "M -36 -18 Q 0 -70 40 -18 M 0 -58 L 0 -82"
    crack = "M -34 30 L -18 20 L -6 34 L 8 22 L 22 36 L 36 26"
    stitch = "".join(f"M {x - 6} 18 L {x + 6} 40 M {x + 6} 18 L {x - 6} 40 " for x in (-20, 0, 20))
    return P(sole, c, 6) + P(strap, c, 6) + P(crack, t, 4) + P(stitch, t, 4), {"draw": 0.9}

def d_shirt(o):
    c, t = o.get("c", CREAM), o.get("t", GOLD)
    return (P("M -40 -50 L -15 -60 Q 0 -45 15 -60 L 40 -50 L 62 -18 L 42 -8 L 42 60 L -42 60 L -42 -8 L -62 -18 Z", c, 6) +
            P("M 40 -50 L 78 -78 M 78 -78 l 34 -6 l 5 26 l -34 6 z", t, 4) + T(96, -60, "₹", 20, t, "Hind", 600)), {"draw": 1.0}

def d_pocket(o):
    c = o.get("c", CREAM)
    return (P("M -55 -45 L 55 -45 L 55 35 Q 0 70 -55 35 Z", c, 6) + P("M -45 -33 L 45 -33", c, 3) +
            P("M -12 -45 Q -30 -95 -5 -100 Q 20 -95 12 -45", c, 4)), {"draw": 0.9}

def d_moth(o):
    c = o.get("c", "#e8dcc6")
    return (P("M 0 -14 L 0 14", c, 4) + P("M 0 -6 C -30 -36, -46 0, 0 4 M 0 -6 C 30 -36, 46 0, 0 4", c, 4) +
            P("M 0 6 C -22 18, -24 34, 0 12 M 0 6 C 22 18, 24 34, 0 12", c, 3) + P("M -2 -14 l -8 -12 M 2 -14 l 8 -12", c, 2)), {"draw": 0.5, "anim": "drift", "dx": 40, "dy": -170}

def d_bubble(o):
    c, txt, w = o.get("c", CREAM), o["text"], o.get("w", 420)
    h, x0 = 110, -w / 2
    path = (f"M {x0 + 30} {-h/2} L {w/2 - 30} {-h/2} Q {w/2} {-h/2} {w/2} {-h/2 + 30} L {w/2} {h/2 - 30} Q {w/2} {h/2} {w/2 - 30} {h/2} "
            f"L {-w*0.1} {h/2} L {-w*0.24} {h/2 + 40} L {-w*0.22} {h/2} L {x0 + 30} {h/2} Q {x0} {h/2} {x0} {h/2 - 30} L {x0} {-h/2 + 30} Q {x0} {-h/2} {x0 + 30} {-h/2} Z")
    fill = f'<path class="f" d="{path}" style="fill:rgba(30,20,12,.55)"/>'
    return fill + P(path, c, 5) + T(0, 16, txt, o.get("size", 46), c, o.get("font", "Noto Serif Kannada"), 600), {"draw": 0.8, "fat": 0.5}

def d_heartbeat(o):
    c, w = o.get("c", "#ff8a7a"), o.get("w", 700) / 2
    return P(f"M {-w} 0 L -70 0 L -50 -40 L -25 50 L 0 -80 L 25 30 L 40 0 L {w} 0", c, 5), {"draw": 2.4}

def d_drops(o):
    c = o.get("c", SKY)
    return "".join(P(drop(x, y, 1.1), c, 4) for (x, y) in o.get("pts", [(0, 0), (40, 30), (-35, 40)])), {"draw": 0.5, "stagger": 0.2}

def d_rays(o):
    c, r0, r1, n = o.get("c", GOLD), o.get("r0", 70), o.get("r1", 120), o.get("n", 12)
    return P(" ".join(f"M {r0*math.cos(a):.0f} {r0*math.sin(a):.0f} L {r1*math.cos(a):.0f} {r1*math.sin(a):.0f}" for a in [k * 2 * math.pi / n for k in range(n)]), c, 5), {"draw": 0.8}

def hand(s, c, flip=False):
    f = -1 if flip else 1
    pts = (f"M {-150*f*s} {16*s} L {-58*f*s} {16*s} Q {-18*f*s} {16*s} {-14*f*s} {-6*s} "
           f"Q {-12*f*s} {-26*s} {-40*f*s} {-28*s} L {-58*f*s} {-28*s} Q {-44*f*s} {-56*s} {-62*f*s} {-60*s} Q {-76*f*s} {-52*s} {-86*f*s} {-28*s} L {-150*f*s} {-28*s}")
    return P(pts, c, 6)

def d_hands(o):
    c1, c2 = o.get("c", CREAM), o.get("c2", SAFF)
    gap = o.get("gap", 150)
    big = f'<g class="mover" data-mx="{gap}" data-mdur="1.4" data-mat="0.3"><g transform="translate({-gap} 0)">{hand(1, c1)}</g></g>'
    small = f'<g class="mover" data-mx="{-gap}" data-mdur="1.4" data-mat="0.3"><g transform="translate({gap} 6)">{hand(0.62, c2, True)}</g></g>'
    return big + small + P(heart(0, -95, 0.6), ROSE, 5), {"draw": 0.9}

def d_heights(o):
    c = o.get("c", "#5b4636")
    out = ""
    for i, a in enumerate(o.get("ages", [3, 7, 12, 18])):
        y = -i * o.get("step", 130)
        out += P(f"M 0 {y} L 130 {y}", c, 7) + T(156, y + 14, str(a), 46, c, "Caveat", 700, "start")
    return out, {"draw": 0.5, "stagger": 0.9, "fstagger": 0.9, "fat": 0.4}

def d_bus(o):
    c = o.get("c", CREAM)
    wins = "".join(P(f"M {x} -28 L {x + 26} -28 L {x + 26} -6 L {x} -6 Z", c, 3) for x in (-78, -44, -10, 24))
    return (P("M -92 -42 L 78 -42 Q 96 -42 96 -24 L 96 30 L -92 30 Z", c, 6) + wins + C(-55, 34, 14, c, 5) + C(55, 34, 14, c, 5) +
            P("M -120 -10 L -140 -10 M -116 8 L -146 8", c, 4)), {"draw": 0.9, "anim": "drift", "dx": 760, "dy": 0}

def d_wave(o):
    c = o.get("c", CREAM)
    return P("M -26 -36 Q -44 0 -26 36 M -46 -50 Q -70 0 -46 50 M 26 -36 Q 44 0 26 36 M 46 -50 Q 70 0 46 50", c, 5), {"draw": 0.6, "pulse": "", "stagger": 0.1}

def d_cloud(o):
    c = o.get("c", "#f3ece1")
    path = "M -70 22 Q -96 22 -88 0 Q -96 -34 -54 -32 Q -42 -64 -6 -52 Q 22 -76 46 -46 Q 88 -50 82 -12 Q 104 16 70 22 Z"
    return f'<path class="f" d="{path}" style="fill:rgba(245,238,226,.88)"/>' + P(path, c, 5), {"draw": 0.6, "anim": "drift", "dx": 0, "dy": 0}

def d_envelope(o):
    c, g = o.get("c", CREAM), o.get("g", GOLD)
    return (P("M -66 -42 L 66 -42 L 66 42 L -66 42 Z", c, 6) + P("M -66 -42 L 0 8 L 66 -42", c, 5) +
            f'<g class="mover" data-my="-90" data-mdur="1.2" data-mat="0.8">{T(0, -10, "₹", 64, g, "Hind", 700)}</g>'), {"draw": 0.8, "fat": 0.9}

def d_pages(o):
    c = o.get("c", CREAM)
    out = ""
    for i in range(3):
        out += f'<g class="mover" data-mx="{140 + 60*i}" data-my="{-150 - 40*i}" data-mat="{0.4 + 0.9*i}" data-mdur="1.6">' + P("M -36 -44 L 36 -44 L 36 44 L -36 44 Z M -24 -24 L 24 -24 M -24 -6 L 24 -6 M -24 12 L 10 12", c, 4) + "</g>"
    return P("M -48 -56 L 48 -56 L 48 56 L -48 56 Z M -30 -66 L -30 -46 M 30 -66 L 30 -46", c, 5) + out, {"draw": 0.7}

def d_glints(o):
    c = o.get("c", "#ffffff")
    return "".join(P(glint(x, y, r), c, 3) for (x, y, r) in o.get("pts", [(0, 0, 14), (40, 20, 9), (-30, 30, 8)])), {"draw": 0.35, "stagger": 0.25}

def d_snail(o):
    c = o.get("c", CREAM)
    return (P("M 0 0 m -30 0 a 30 30 0 1 1 60 0 a 22 22 0 1 1 -44 0 a 14 14 0 1 1 28 0", c, 5) +
            P("M -48 30 L 44 30 Q 66 30 66 8 L 62 -14 M 66 8 L 78 -12", c, 5) + FC(62, -16, 4, c) + FC(79, -14, 4, c)), {"draw": 0.9, "anim": "drift", "dx": 70, "dy": 0}

def d_heartbig(o):
    c, s = o.get("c", ROSE), o.get("hs", 1)
    return (f'<path class="f" d="{heart(0, 0, s)}" style="fill:rgba(255,90,110,.28)"/>' + P(heart(0, 0, s), c, 7) +
            P(f"M {-62*s} {-40*s} l {-16*s} {-10*s} M {-66*s} {-10*s} l {-20*s} 0 M {62*s} {-40*s} l {16*s} {-10*s} M {66*s} {-10*s} l {20*s} 0", CREAM, 4)), {"draw": 0.6}

def d_hearts(o):
    c = o.get("c", PINK)
    return "".join(P(heart(x, y, s), c, 5) for (x, y, s) in o.get("pts", [(0, 0, .7), (60, -60, .5), (-50, -90, .4)])), {"draw": 0.6, "stagger": 0.45, "anim": "drift", "dx": 0, "dy": -150}

def d_bunting(o):
    w = o.get("w", 1960)
    cols = [TURM, GREEN, RED]
    n = o.get("n", 10)
    out = P(f"M -20 0 Q {w*0.25} {o.get('sag', 110)} {w*0.5} 30 T {w + 20} 20", CREAM, 4)
    for i in range(n):
        x = 80 + i * (w - 140) / (n - 1)
        t = x / w
        y = 4 + 4 * o.get("sag", 110) * t * (1 - t) * (0.55 if t < .5 else 0.35)
        out += f'<path class="f" d="M {x - 26:.0f} {y:.0f} l 52 2 l -26 46 z" style="fill:{cols[i % 3]}"/>'
    return out, {"draw": 1.1, "fstagger": 0.07, "fat": 0.6}

def d_eyes(o):
    c = o.get("c", CREAM)
    out = ""
    for (x, y) in o.get("pts", [(0, 0)]):
        out += (f'<ellipse class="f" cx="{x - 18}" cy="{y}" rx="15" ry="19" style="fill:#fffaf0"/><ellipse class="f" cx="{x + 18}" cy="{y}" rx="15" ry="19" style="fill:#fffaf0"/>'
                + FC(x - 14, y + 4, 7, "#2a1a0e") + FC(x + 22, y + 4, 7, "#2a1a0e"))
    return out, {"anim": "peep", "fstagger": 0.02}

def d_jingle(o):
    c = o.get("c", TURM)
    return P("M -40 -10 l -18 -8 M -44 10 l -22 0 M 40 -14 l 16 -12 M 48 8 l 22 -2", c, 4) + C(-62, -26, 6, c, 4) + C(64, -28, 6, c, 4), {"draw": 0.3, "stagger": 0.05}

def d_doll(o):
    c, sk = o.get("c", CREAM), o.get("sk", RED)
    return (C(0, -52, 15, c, 5) + f'<path class="f" d="M -28 34 L 0 -34 L 28 34 Z" style="fill:{sk}"/>' + P("M -28 34 L 0 -34 L 28 34 Z", c, 5) +
            P("M -10 -20 L -38 -48 M 10 -20 L 38 -44", c, 5) + P("M -10 34 L -12 56 M 10 34 L 12 56", c, 5)), {"draw": 0.7, "pulse": ""}

def d_smile(o):
    c = o.get("c", CREAM)
    return P("M -70 0 Q 0 56 70 0", c, 7) + P("M -78 -12 L -66 6 M 78 -12 L 66 6", c, 5), {"draw": 0.6}

def d_confetti(o):
    cols = o.get("cols", [TURM, GREEN, RED, CREAM])
    out = ""
    for i in range(o.get("n", 36)):
        a = i * 2.39996
        r = 180 + 260 * (0.5 + 0.5 * math.sin(i * 7.3))
        x, y = r * math.cos(a), r * math.sin(a) * 0.7 + 60
        out += f'<g class="piece" data-x="{x:.0f}" data-y="{y:.0f}" data-r="{(i*47) % 360}"><rect class="f" x="-7" y="-4" width="14" height="8" style="fill:{cols[i % len(cols)]}"/></g>'
    return out, {"fstagger": 0.0, "fat": 0.0, "bdur": 1.8}

def d_balloons(o):
    out = ""
    for (x, y, c) in o.get("pts", [(0, 0, RED), (70, 30, TURM), (-60, 40, GREEN)]):
        out += f'<ellipse class="f" cx="{x}" cy="{y}" rx="28" ry="36" style="fill:{c};opacity:.92"/>' + P(f"M {x} {y + 36} q -10 30 4 60 q 10 30 -4 60", CREAM, 3)
    return out, {"anim": "drift", "dx": 40, "dy": -520, "draw": 0.6}

def d_wheel(o):
    c, r = o.get("c", CREAM), o.get("r", 120)
    spokes = " ".join(f"M 0 0 L {r*math.cos(a):.0f} {r*math.sin(a):.0f}" for a in [k * math.pi / 4 for k in range(8)])
    cab = "".join(C(round(r*math.cos(a)), round(r*math.sin(a)), 10, TURM, 4) for a in [k * math.pi / 4 for k in range(8)])
    return f'<g class="spinner" data-deg="200">{C(0, 0, r, c) + P(spokes, c, 4) + cab}</g>' + P(f"M -60 {r + 60} L 0 0 L 60 {r + 60}", c, 6), {"draw": 1.1}

def d_stophand(o):
    c = o.get("c", PINK)
    return (P("M -34 60 L -34 -10 M -34 -10 L -34 -60 Q -34 -72 -22 -72 Q -12 -72 -12 -60 L -12 -20 M -12 -60 L -12 -76 Q -12 -88 0 -88 Q 12 -88 12 -76 L 12 -20 "
              "M 12 -70 Q 12 -82 24 -82 Q 36 -82 36 -70 L 36 -14 M 36 -56 Q 36 -66 46 -66 Q 56 -66 56 -56 L 56 20 Q 56 60 16 66 L -34 60 M -34 10 Q -60 -10 -66 10 Q -60 30 -34 40", c, 5)), {"draw": 0.9}

def d_dad(o):
    c = o.get("c", CREAM)
    return (C(0, 0, 56, c, 6) + P("M -60 -24 Q -64 -78 0 -84 Q 64 -78 60 -24 Q 30 -40 0 -36 Q -30 -40 -60 -24", "#e0503c", 6) +
            P("M -32 -12 L -12 -4 M 32 -12 L 12 -4", c, 6) + FC(-20, 8, 5, c) + FC(20, 8, 5, c) +
            P("M -44 30 Q -22 12 0 26 Q 22 12 44 30 Q 52 22 48 12 M -44 30 Q -52 22 -48 12", c, 6) + P("M -14 44 Q 0 38 14 44", c, 4)), {"draw": 1.0, "pulse": ""}

def d_mangalsutra(o):
    c, g = o.get("c", "#1a1a1a"), GOLD
    out = ""
    for i in range(23):
        t = i / 22
        x, y = -110 + 220 * t, -60 + 150 * (1 - (2 * t - 1) ** 2)
        out += FC(round(x), round(y), 6, "#222" if i % 3 else g)
    return out + FC(-14, 104, 15, g) + FC(14, 104, 15, g) + P(heart(0, -120, .5), ROSE, 4), {"fstagger": 0.05, "draw": 0.5}

def d_ropes(o):
    c = o.get("c", "#f0d9a8")
    return "".join(P(f"M -260 {y} q 65 -24 130 0 t 130 0 t 130 0 t 130 0", c, 7) for y in (-30, 10, 50)), {"draw": 1.0, "stagger": 0.2, "anim": "drift", "dx": -60, "dy": 0}

def d_bangles(o):
    out = P("M -50 120 L -40 -60 M 50 120 L 40 -60", CREAM, 6)
    for i in range(6):
        y = 40 - i * 22
        out += f'<ellipse class="f" cx="0" cy="{y}" rx="52" ry="12" style="fill:none;stroke:{GREEN if i % 3 else TURM};stroke-width:9"/>'
    return out, {"draw": 0.5, "fstagger": 0.22, "fat": 0.5}

def d_raindrop(o):
    c = o.get("c", "#dff2ff")
    ripples = "".join(f'<ellipse class="d" cx="0" cy="40" rx="{r}" ry="{r*0.3:.0f}" style="stroke:{c};stroke-width:4"/>' for r in (30, 60, 95))
    return f'<g class="mover" data-my="40" data-mdur="0.5">{P(drop(0, -60, 2.2), c, 5)}</g>' + ripples, {"draw": 0.5, "stagger": 0.25}

def d_notes(o):
    c = o.get("c", "#fffaf0")
    out = ""
    for (x, y) in o.get("pts", [(0, 0), (70, -50), (-60, -80)]):
        out += f'<ellipse class="f" cx="{x}" cy="{y}" rx="13" ry="10" transform="rotate(-20 {x} {y})" style="fill:{c}"/>' + P(f"M {x + 12} {y - 2} L {x + 12} {y - 62} Q {x + 30} {y - 52} {x + 34} {y - 36}", c, 4)
    return out, {"anim": "drift", "dx": 30, "dy": -140, "draw": 0.6, "stagger": 0.3}

def flower(x, y, c, s=1):
    out = ""
    for k in range(5):
        a = k * 72
        out += f'<ellipse class="f" cx="{x}" cy="{y - 14*s:.1f}" rx="{8*s:.1f}" ry="{14*s:.1f}" transform="rotate({a} {x} {y})" style="fill:{c}"/>'
    return out + FC(x, y, round(6 * s), "#ff9f1c")

def d_flowers(o):
    cols = o.get("cols", ["#ffd23f", "#ffb3c1", "#fffaf0"])
    return "".join(flower(x, y, cols[i % len(cols)], s) for i, (x, y, s) in enumerate(o["pts"])), {"fstagger": 0.04, "fat": 0.1}

def d_clock(o):
    c = o.get("c", "#fffaf0")
    ticks = " ".join(f"M {50*math.cos(a):.0f} {50*math.sin(a):.0f} L {58*math.cos(a):.0f} {58*math.sin(a):.0f}" for a in [k * math.pi / 6 for k in range(12)])
    return (C(0, 0, 66, c) + P(ticks, c, 4) + f'<g class="spinner" data-deg="1440">{P("M 0 0 L 0 -46", c, 5)}</g>' +
            f'<g class="spinner" data-deg="120">{P("M 0 0 L 30 0", c, 7)}</g>'), {"draw": 0.8}

def d_twodots(o):
    c1, c2, g = o.get("c", "#fffaf0"), o.get("c2", PINK), o.get("gap", 260)
    return (f'<g class="mover" data-mx="{g/2 - 14}"><circle class="f" cx="{-g/2}" cy="0" r="14" style="fill:{c1}"/></g>'
            f'<g class="mover" data-mx="{-g/2 + 14}"><circle class="f" cx="{g/2}" cy="0" r="14" style="fill:{c2}"/></g>'
            + f'<g class="mover" data-my="-10" data-mat="{1.0}">{P(heart(0, -46, .45), PINK, 4)}</g>'), {"draw": 0.5, "fat": 0.0}

def d_boat(o):
    c = o.get("c", "#fffaf0")
    return P("M -70 0 L 70 0 L 46 28 L -46 28 Z M -36 0 L 0 -58 L 36 0 M 0 -58 L 0 0", c, 5), {"draw": 0.9, "anim": "drift", "dx": 260, "dy": -10}

def d_constellation(o):
    c = o.get("c", "#fffaf0")
    pts = []
    for k in range(14):
        t = k / 14 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x * 9, y * 9))
    dots = "".join(FC(round(x), round(y), 5, c) for x, y in pts)
    line = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"
    return dots + P(line, "rgba(255,250,240,.75)", 2.5), {"fstagger": 0.08, "fat": 0.0, "draw": 2.0}

def d_flag(o):
    c = o.get("c", "#fffaf0")
    return P("M 0 70 L 0 -70", c, 5) + P("M 0 -66 Q 30 -84 56 -66 Q 82 -48 108 -64 L 108 -14 Q 82 2 56 -16 Q 30 -34 0 -16", c, 5), {"draw": 0.9, "pulse": ""}

def d_steam(o):
    c = o.get("c", "#fffaf0")
    return P("M 0 90 Q -24 60 0 36 Q 22 12 0 -6 " + heart(0, -50, .8).replace("M", "L", 1).replace(" Z", ""), c, 5), {"draw": 2.0}

def d_uline(o):
    c, w = o.get("c", "#ffe9a8"), o.get("w", 760)
    return P(f"M 0 0 C {w*0.27} -12, {w*0.54} 12, {w*0.82} -4 S {w*0.96} -16, {w} 0", c, 5) + P(f"M {w} 0 c 20 20 50 -10 30 -24 c -14 -10 -30 10 -14 22", c, 4), {"draw": 1.2, "stagger": 0.9}

def d_sparkle(o):
    return d_glints({"at": [(0, 0, 26)], "c": o.get("c", "#fff6c8")})

DOODLES = {k[2:]: v for k, v in globals().items() if k.startswith("d_")}

# ---------------------------------------------------------------- themes
THEMES = {
    "appana": {
        "font": "Noto Serif Kannada", "fontfile": ("Noto Serif Kannada", "NotoSerifKannada.ttf", "100 900"),
        "css": ".ly .in{color:#fff4dc;text-shadow:0 2px 18px rgba(0,0,0,.5)} .r1 .in{font-size:90px;font-weight:700} .r2 .in{font-size:64px;font-weight:500;color:#ffe3b0}"
               " .echo .in{font-style:italic;font-weight:500;opacity:.9} .ctitle{font-family:'Noto Serif Kannada';font-weight:700;font-size:150px;color:#fff4dc;text-shadow:0 4px 30px rgba(0,0,0,.55)}"
               " .csub{font:600 24px/1 Georgia,serif;letter-spacing:.5em;color:rgba(255,244,220,.85)}",
        "shade": "linear-gradient(180deg, rgba(20,10,0,0) 45%, rgba(20,10,0,.5) 80%, rgba(20,10,0,.72) 100%), radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.35) 100%)",
        "mark": "rgba(255,244,220,.72)", "mode": "rise",
    },
    "ilkal": {
        "font": "Baloo Tamma 2", "fontfile": ("Baloo Tamma 2", "BalooTamma2.ttf", "400 800"),
        "css": ".ly .in{color:#fff3d6;text-shadow:0 3px 16px rgba(40,5,8,.6)} .r1 .in{font-size:74px;font-weight:700} .r2 .in{font-size:82px;font-weight:800;color:#ffc531}"
               " .her .in{color:#ffc2d1} .her.r2 .in{color:#ff8fa8} .chorus.r1 .in{font-size:84px;color:#fff3d6} .chorus.r2 .in{font-size:96px;color:#ffc531}"
               " .echo .in{font-size:66px;font-style:italic;color:#ffc531}"
               " .ctitle{font-family:'Baloo Tamma 2';font-weight:800;font-size:150px;color:#ffc531;text-shadow:0 6px 0 #5c0d1a,0 10px 30px rgba(0,0,0,.5)}"
               " .csub{font:600 24px/1 Georgia,serif;letter-spacing:.5em;color:#fff3d6}",
        "shade": "linear-gradient(90deg, rgba(40,8,10,0) 40%, rgba(40,8,10,.42) 70%, rgba(40,8,10,.58) 100%), linear-gradient(180deg, rgba(0,0,0,0) 70%, rgba(40,8,10,.35) 100%)",
        "mark": "rgba(255,243,214,.78)", "mode": "rise",
    },
    "kannalle": {
        "font": "Noto Serif Kannada", "fontfile": ("Noto Serif Kannada", "NotoSerifKannada.ttf", "100 900"),
        "css": ".ly .in{color:#fffaf0;text-shadow:0 2px 20px rgba(10,14,20,.55)} .r1 .in{font-size:88px;font-weight:600} .r2 .in{font-size:68px;font-weight:400;color:#ffe9a8}"
               " .her .in{color:#ffe0ea} .her.r2 .in{color:#ffc2d1} .chorus.r1 .in{font-size:92px}"
               " .ctitle{font-family:'Noto Serif Kannada';font-weight:600;font-size:96px;color:#24345a}"
               " .csub{font:600 20px/1 Georgia,serif;letter-spacing:.5em;color:#5a6a8a}",
        "shade": "linear-gradient(90deg, rgba(20,24,30,.55) 0%, rgba(20,24,30,.22) 45%, rgba(20,24,30,0) 62%)",
        "mark": "rgba(255,250,240,.72)", "mode": "ink",
    },
}

THEMES["innonde"] = {
    "font": "Akaya Kanadaka", "fontfile": ("Akaya Kanadaka", "AkayaKanadaka-Regular.ttf", "400"),
    "css": ".side-left{left:104px} .ly .in{color:#fff6ef;line-height:1.25;text-shadow:0 0 22px rgba(10,0,8,.85),0 3px 14px rgba(0,0,0,.7)} .r1 .in{font-size:92px} .r2 .in{font-size:104px;color:#ffb3c4}"
           " .her.r2 .in{color:#ffc46b}"
           " .chorus .in{color:#ff4a5c;text-shadow:0 0 4px rgba(255,150,150,.55),0 0 26px rgba(255,20,60,.75),0 0 70px rgba(255,0,70,.45),0 3px 12px rgba(0,0,0,.75)} .chorus.r1 .in{font-size:116px} .chorus.r2 .in{font-size:116px;color:#fff1ea}"
           " .echo .in{font-size:120px}",
    "shade": "linear-gradient(90deg, rgba(12,2,12,.3) 0%, rgba(12,2,12,.2) 28%, rgba(12,2,12,0) 50%), linear-gradient(180deg, rgba(0,0,0,0) 78%, rgba(8,0,8,.4) 100%)",
    "mark": "rgba(255,240,235,.75)", "mode": "rise",
}

THEMES["sari"] = {   # "App clean" in Fonts.md
    "font": "Google Sans", "fontfile": ("Google Sans", "GoogleSans.ttf", "400 700"),
    "css": ".side-left{left:92px} .ly .in{font-weight:700;letter-spacing:-.01em;color:#fffaf0;line-height:1.25;text-shadow:0 2px 14px rgba(6,24,24,.55),0 0 44px rgba(6,24,24,.45)} .r1 .in{font-size:78px} .r2 .in{font-size:92px;color:#ffc531}"
           " .her .in{color:#fffaf0} .her.r2 .in{color:#ffb59a}"
           " .chorus.r1 .in{font-size:112px} .chorus.r2 .in{font-size:118px;color:#ffc531} .echo .in{font-size:118px;color:#ffc531}",
    "shade": "linear-gradient(90deg, rgba(8,30,30,.42) 0%, rgba(8,30,30,.26) 26%, rgba(8,30,30,0) 46%), linear-gradient(180deg, rgba(0,0,0,0) 76%, rgba(6,18,18,.38) 100%)",
    "mark": "rgba(255,250,240,.75)", "mode": "rise",
}

THEMES["volume"] = {   # "Club poster" in Fonts.md
    "font": "Anek Kannada", "fontfile": ("Anek Kannada", "AnekKannada.ttf", "100 800; font-stretch:75% 125%"),
    "css": ".side-left{left:88px} .ly .in{font-weight:800;font-stretch:75%;letter-spacing:-.01em;color:#fff7e8;line-height:1.3;text-shadow:0 3px 0 rgba(60,8,30,.55),0 6px 26px rgba(30,4,10,.6)} .r1 .in{font-size:92px} .r2 .in{font-size:104px;color:#ffc21a}"
           " .chorus.r1 .in{font-size:122px} .chorus.r2 .in{font-size:158px;color:#ffc21a} .echo .in{font-size:112px;color:#ffc21a}",
    "shade": "linear-gradient(90deg, rgba(30,6,8,.5) 0%, rgba(30,6,8,.32) 26%, rgba(30,6,8,0) 44%), linear-gradient(180deg, rgba(0,0,0,0) 74%, rgba(14,4,8,.45) 100%)",
    "mark": "rgba(255,247,232,.75)", "mode": "rise",
}

THEMES["yenne"] = {   # Anek Kannada as lit tubes: pale core, amber and pink glow like the bar sign
    "font": "Anek Kannada", "fontfile": ("Anek Kannada", "AnekKannada.ttf", "100 800; font-stretch:75% 125%"),
    "css": ".side-left{left:72px} .ly .in{font-weight:700;font-stretch:86%;line-height:1.28;color:#fff0c9;text-shadow:0 0 4px #ffb52e,0 0 12px rgba(255,140,20,.95),0 0 30px rgba(255,110,0,.8),0 0 64px rgba(255,90,0,.55)} .r1 .in{font-size:104px}"
           " .r2 .in{font-size:104px;color:#ffe6f7;text-shadow:0 0 4px #ff5fcd,0 0 12px rgba(255,40,180,.95),0 0 30px rgba(255,0,160,.8),0 0 64px rgba(255,0,150,.55)} .echo .in{font-size:170px}",
    "shade": "linear-gradient(90deg, rgba(20,2,16,.45) 0%, rgba(20,2,16,.25) 26%, rgba(20,2,16,0) 42%), linear-gradient(180deg, rgba(0,0,0,0) 74%, rgba(10,2,8,.4) 100%)",
    "mark": "rgba(255,240,235,.75)", "mode": "rise",
}

# ---------------------------------------------------------------- helpers
class Lanes:
    def __init__(self, base): self.base, self.ends = base, []
    def take(self, s, e):
        for i, end in enumerate(self.ends):
            if end <= s + 1e-6:
                self.ends[i] = e
                return self.base + i
        self.ends.append(e)
        return self.base + len(self.ends) - 1

def r3(x): return f"{x:.3f}".rstrip("0").rstrip(".")

def couplets(lines):
    out, i = [], 0
    while i < len(lines):
        a = lines[i]
        b = lines[i + 1] if i + 1 < len(lines) and lines[i + 1]["section"] == a["section"] and not a.get("echo") and not lines[i + 1].get("echo") else None
        out.append([a] + ([b] if b else []))
        i += 2 if b else 1
    return out

def photo_at(photos, t):
    cur = photos[0]
    for p in photos:
        if p["start"] <= t + 0.01: cur = p
    return cur

# ---------------------------------------------------------------- build
def build(song_dir, short=None, out_dir=None):
    plan = json.load(open(os.path.join(song_dir, "plan.json"), encoding="utf-8"))
    lyr = json.load(open(os.path.join(song_dir, "lyrics.json"), encoding="utf-8"))
    th = THEMES[plan["theme"]]
    D = plan["duration"]
    t0, t1 = (0.0, D) if not short else (short["start"], short["end"])
    vertical = short is not None
    VW, VH = (1080, 1920) if vertical else (W, H)
    SD = t1 - t0  # output duration

    def win(s, e):  # map song time window to output, None if outside
        s2, e2 = max(s, t0), min(e, t1)
        if e2 - s2 < 0.05: return None
        return s2 - t0, e2 - s2

    body, lanes_p, lanes_d, lanes_l, lanes_c = [], Lanes(2), Lanes(20), Lanes(60), Lanes(90)
    stage = []  # photo / particle / doodle layers (inside the 16:9 stage)

    # photos (crossfade 1.1 s: each photo begins 1.1 s before the previous ends)
    photos = plan["photos"]
    for i, p in enumerate(photos):
        fl = p.get("fade", 1.1)  # crossfade length
        s = p["start"] - (fl if i else 0)
        e = photos[i + 1]["start"] if i + 1 < len(photos) else D
        w_ = win(s, e)
        if not w_: continue
        st, du = w_
        fade = fl if (i and s >= t0) else 0
        z = p.get("zoom", [1.0, 1.045])
        shift = f";left:{short.get('focus', 960) - p['sx']:.0f}px" if vertical and "sx" in p else ""
        stage.append(f'<div id="ph{i}" class="clip photo" data-start="{r3(st)}" data-duration="{r3(du)}" data-track-index="{lanes_p.take(st, st + du)}" '
                     f'data-z0="{z[0]}" data-z1="{z[1]}" data-fadein="{fade}" style="z-index:{1 + i}{shift}"><div class="pin">'
                     f'<img src="{p["src"]}" alt="" style="transform-origin:{p.get("origin", "50% 50%")};object-position:{p.get("pos", "50% 50%")}"/>'
                     f'</div></div>')

    stage.append(f'<div id="shade" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="5"></div>')
    for pi_, pa in enumerate(plan.get("particles", [])):
        spans = []
        for a, b in pa.get("on", [[0, D]]):
            w_ = win(a, b)
            if w_: spans.append(f"{r3(w_[0])}:{r3(w_[0] + w_[1])}")
        stage.append(f'<div id="partwrap{pi_}" class="clip partwrap" data-start="0" data-duration="{r3(SD)}" data-track-index="{6 + pi_}"><svg id="particles{pi_}" class="particles" viewBox="0 0 1920 1080" '
                     f'data-kind="{pa["kind"]}" data-n="{pa.get("n", 40)}" data-on="{",".join(spans) or "0:0"}"></svg></div>')

    # doodles
    for k, d in enumerate(plan.get("doodles", [])):
        if vertical and "short" in d:
            if d["short"] is False: continue
            d = {**d, **d["short"]}
        w_ = win(d["at"], d["end"])
        if not w_: continue
        st, du = w_
        shapes, meta = DOODLES[d["type"]](d)
        meta = dict(meta); meta.update({k2: v for k2, v in d.items() if k2 in ("draw", "stagger", "fstagger", "fat", "anim", "dx", "dy", "mat", "mdur", "pscale", "bdur")})
        pulse = d.get("pulse")
        if pulse is not None: meta["pulse"] = ",".join(r3(p - t0) for p in pulse if t0 <= p <= t1)
        elif meta.get("pulse") == "": meta.pop("pulse")
        if "mat" in meta and d["at"] < t0: meta["mat"] = max(0, meta["mat"] - (t0 - d["at"]))
        meta["ox"], meta["oy"] = d["x"], d["y"]
        attrs = " ".join(f'data-{a}="{v}"' for a, v in meta.items())
        s_ = d.get("s", 1)
        rot = f" rotate({d['rot']})" if d.get("rot") else ""
        stage.append(f'<svg id="dd{k}" class="clip doodle" data-start="{r3(st)}" data-duration="{r3(du)}" data-track-index="{lanes_d.take(st, st + du)}" {attrs} '
                     f'viewBox="0 0 1920 1080"{' style="z-index:75"' if d.get("top") else ""}><g class="fade"><g transform="translate({d["x"]} {d["y"]}) scale({s_}){rot}"><g class="anim"><g class="pulse"><g class="boil">'
                     f'{shapes}</g></g></g></g></g></svg>')

    # party light on the beat
    if plan.get("glow"):
        beats = json.load(open(os.path.join(song_dir, "beats.json"))); g = plan["glow"]
        bl = [b for b, s in zip(beats["beats"], beats["strength"]) if s >= g.get("min", 0.5) and any(a <= b < e for a, e in g["on"]) and t0 <= b <= t1]
        stage.append(f'<div id="glowwrap" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="9" style="position:absolute;inset:0;z-index:29;mix-blend-mode:screen">'
                     f'<div id="beatglow" data-peak="{g.get("peak", 0.5)}" data-beats="{",".join(r3(b - t0) for b in bl)}" style="position:absolute;inset:0;opacity:0;background:{g["css"]}"></div></div>')

    # border band (Ilkal)
    if plan.get("band"):
        beats = json.load(open(os.path.join(song_dir, "beats.json")))
        bl = [b for b, s in zip(beats["beats"], beats["strength"]) if s >= plan["band"].get("min", 0.75)
              and any(a <= b < e for a, e in plan["band"]["pulse"]) and t0 <= b <= t1]
        body.append(f'<div id="band" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="8"><div id="bandglow" data-beats="{",".join(r3(b - t0) for b in bl)}"></div></div>')

    # lyrics
    mode = th["mode"]
    allc = couplets(lyr)
    pop_words = plan.get("pop_words", {})
    for ci, cp in enumerate(allc):
        nxt = allc[ci + 1][0]["start"] if ci + 1 < len(allc) else D
        last = cp[-1]
        exit_end = min(nxt - 0.2, max(last["end"] + 1.4, last["end"] + 0.4))
        ph = photo_at(photos, cp[0]["start"])
        ly = ph.get("lyr", plan["lyr"])
        for ri, L in enumerate(cp):
            s = L["start"] - 0.15
            w_ = win(s, exit_end)
            if not w_: continue
            st, du = w_
            sec = L["section"]
            role = "her" if "Female" in sec and "Male" not in sec else ("chorus" if "Chorus" in sec else "him")
            cls = f"r{ri + 1} {role}" + (" echo" if L.get("echo") else "")
            words = L["text"].split()
            span = min(max(L["end"] - L["start"], 0.8) * (0.75 if mode == "ink" else 0.5), 2.4 if mode == "ink" else 1.6)
            pops = []
            for wi, wd in enumerate(words):
                for key, offs in pop_words.items():
                    if key in wd:
                        n = sum(1 for x in words[:wi] if key in x)
                        if n < len(offs): pops.append(f"{wi}:{r3(L['start'] + offs[n] - t0)}")
            if vertical:
                side, top, maxw = "center", short["lyr_y"] + ri * short.get("gap", 120), 960
            else:
                side, top, maxw = ly["side"], ly["y"] + ri * ly.get("gap", 112), ly.get("maxw", 1150)
            wspans = "".join(f'<span class="w">{html.escape(w)}</span>' for w in words)
            body.append(f'<div id="ly{ci}_{ri}" class="clip ly side-{side} {cls}" data-start="{r3(st)}" data-duration="{r3(du)}" data-track-index="{lanes_l.take(st, st + du)}" '
                        f'data-mode="{mode}" data-span="{r3(span)}" data-maxw="{maxw}" data-pop="{",".join(pops)}" style="top:{top}px"><div class="in">{wspans}</div></div>')

    # cards
    for k, c in enumerate(plan.get("cards", [])):
        w_ = win(c["at"], c["end"])
        if not w_: continue
        st, du = w_
        attrs = {"tat": c.get("tat", 0.6), "write": c.get("write", 2.2)}
        for key in ("open", "close"):
            if key in c and t0 <= c[key] <= t1: attrs[key] = r3(c[key] - t0)
        if c.get("fadeout"): attrs["fadeout"] = c["fadeout"]
        if c.get("fadein"): attrs["fadein"] = c["fadein"]
        a = " ".join(f'data-{x}="{y}"' for x, y in attrs.items())
        inner = ""
        if c["kind"] == "weave":
            inner = '<div class="cwrap"><div class="half hl"></div><div class="half hr"></div>'
        elif c["kind"] == "paper":
            inner = '<div class="cwrap"><div class="paper cbg"></div>'
        else:
            inner = '<div class="cwrap">'
        tstyle = c.get("tstyle", "")
        tsz = f' style="font-size:{c["tsize"]}px"' if c.get("tsize") else ""
        inner += f'<div class="ctext" style="{tstyle}"><div class="ctitle"{tsz}>{html.escape(c["title"])}</div><div class="csub">KANNADA KLUB</div></div></div>'
        body.append(f'<div id="card{k}" class="clip card card-{c["kind"]}" data-start="{r3(st)}" data-duration="{r3(du)}" data-track-index="{lanes_c.take(st, st + du)}" {a}>{inner}</div>')

    # audio, wordmark, end fade
    audio = (f'<audio id="song" class="clip" src="assets/song.mp3" data-start="0" data-duration="{r3(SD)}" data-track-index="0" data-volume="1"'
             + (f' data-media-start="{r3(t0)}"' if t0 else "") + "></audio>")
    fd = plan.get("endfade", 2.5) if not vertical else 1.2
    endfade = f'<div id="endwrap" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="99"><div id="endfade" data-fat="{r3(SD - fd)}" data-fd="{fd}"></div></div>'
    if vertical:
        topname = f'<div id="vtitle" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="97"><div class="vt">{html.escape(plan["title"])}</div><div class="vs">KANNADA KLUB</div></div>'
        mark = ""
    else:
        topname = ""
        mark = f'<div id="mark" class="clip" data-start="0" data-duration="{r3(SD)}" data-track-index="98" data-layout-ignore>KANNADA KLUB</div>'

    fam, ffile, fw = th["fontfile"]
    if vertical:
        fx = short.get("focus", 960)
        k_ = VH / H
        tx = VW / 2 - fx * k_
        stage_css = f"#stage{{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;transform:translate({tx:.1f}px,0) scale({k_:.4f})}}"
    else:
        stage_css = "#stage{position:absolute;inset:0}"
    css = f"""
@font-face {{ font-family: "{fam}"; src: url("assets/fonts/{ffile}"); font-weight: {fw}; }}
@font-face {{ font-family: "Caveat"; src: url("assets/fonts/Caveat-700-latin.woff2"); font-weight: 700; }}
@font-face {{ font-family: "Noto Serif Kannada"; src: url("assets/fonts/NotoSerifKannada.ttf"); font-weight: 100 900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{VW}px; height:{VH}px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:{VW}px; height:{VH}px; overflow:hidden; background:#000; }}
{stage_css}
.photo, .photo .pin {{ position:absolute; inset:0; overflow:hidden; }}
.photo img {{ position:absolute; inset:0; width:1920px; height:1080px; object-fit:cover; }}
#shade {{ position:absolute; inset:0; z-index:30; background:{th["shade"] if not vertical else "linear-gradient(180deg,rgba(0,0,0,.25),rgba(0,0,0,0) 25%,rgba(0,0,0,0) 45%,rgba(0,0,0,.45) 75%,rgba(0,0,0,.55))"}; }}
.partwrap {{ position:absolute; inset:0; z-index:31; }} .particles {{ position:absolute; inset:0; width:1920px; height:1080px; }}
.doodle {{ position:absolute; inset:0; width:1920px; height:1080px; z-index:40; overflow:visible; }}
.doodle .d {{ fill:none; stroke-linecap:round; stroke-linejoin:round; }}
.ly {{ position:absolute; white-space:nowrap; z-index:60; font-family:"{th["font"]}", sans-serif; }}
.ly .in {{ display:inline-block; }} .ly .w {{ display:inline-block; margin-right:.26em; }} .ly .w:last-child {{ margin-right:0; }}
.side-left {{ left:140px; }} .side-right {{ right:120px; text-align:right; }} .side-center {{ left:0; width:{VW}px; text-align:center; }}
#mark {{ position:absolute; bottom:{plan.get("mark_bottom", 38)}px; left:0; width:{VW}px; text-align:center; color:{th["mark"]}; font:600 20px/1 Georgia,serif; letter-spacing:.5em; z-index:80; text-shadow:0 1px 3px rgba(0,0,0,.85),0 0 14px rgba(0,0,0,.55); }}
#vtitle {{ position:absolute; top:150px; left:0; width:{VW}px; text-align:center; z-index:80; }}
#vtitle .vt {{ font-family:"{th["font"]}"; font-weight:700; font-size:64px; color:#fff; text-shadow:0 3px 18px rgba(0,0,0,.6); }}
#vtitle .vs {{ margin-top:14px; font:600 20px/1 Georgia,serif; letter-spacing:.5em; color:rgba(255,255,255,.8); }}
#endwrap {{ position:absolute; inset:0; z-index:100; pointer-events:none; }} #endfade {{ position:absolute; inset:0; background:#000; opacity:0; }}
.card {{ position:absolute; inset:0; z-index:85; }} .cwrap {{ position:absolute; inset:0; }}
.ctext {{ position:absolute; left:0; width:{VW}px; top:{VH/2 - 120:.0f}px; text-align:center; }}
.ctitle {{ display:inline-block; }} .csub {{ margin-top:22px; }}
.card-weave .half {{ position:absolute; top:0; width:{VW/2 + 2:.0f}px; height:{VH}px;
  background:
   repeating-linear-gradient(90deg, rgba(122,20,36,.0) 0 22px, rgba(255,197,49,.22) 22px 24px),
   repeating-linear-gradient(0deg, rgba(122,20,36,.0) 0 22px, rgba(255,197,49,.22) 22px 24px),
   linear-gradient(#b3192e,#a3142a); }}
.card-weave .hl {{ left:0; box-shadow: inset -28px 0 0 #5c0d1a, inset -34px 0 0 #ffc531, inset -60px 0 0 #7a1424, inset -64px 0 0 #ffc531; }}
.card-weave .hr {{ right:0; box-shadow: inset 28px 0 0 #5c0d1a, inset 34px 0 0 #ffc531, inset 60px 0 0 #7a1424, inset 64px 0 0 #ffc531; }}
.card-weave .ctext {{ z-index:2; }}
.card-paper .paper {{ position:absolute; left:{VW/2 - 520:.0f}px; top:{VH/2 - 330:.0f}px; width:1040px; height:600px; border-radius:6px;
  background: linear-gradient(90deg, rgba(0,0,0,0) 110px, rgba(220,80,90,.45) 110px 113px, rgba(0,0,0,0) 113px),
   repeating-linear-gradient(180deg, rgba(0,0,0,0) 0 47px, rgba(70,110,170,.28) 47px 49px), #fbf6ea;
  box-shadow: 0 30px 80px rgba(0,0,0,.45); transform: rotate(-1.5deg); }}
#band {{ position:absolute; left:0; bottom:0; width:{VW}px; height:64px; z-index:55;
  background: repeating-linear-gradient(90deg, #ffc531 0 14px, #7a1424 14px 28px) top / 100% 10px no-repeat, linear-gradient(180deg, #7a1424 10px, #5c0d1a 64px); }}
#band::after {{ content:""; position:absolute; left:0; right:0; top:18px; height:22px;
  background: repeating-linear-gradient(90deg, transparent 0 8px, #ffc531 8px 10px, transparent 10px 18px), linear-gradient(180deg, transparent 9px, #ffc531 9px 13px, transparent 13px); opacity:.9; }}
#bandglow {{ position:absolute; inset:-6px 0 0 0; background:linear-gradient(180deg, rgba(255,214,90,.9), rgba(255,197,49,0)); opacity:0; mix-blend-mode:screen; }}
{th["css"]}
{plan.get("css", "")}
{short.get("css", "") if vertical else ""}
"""
    page = f"""<!doctype html>
<html lang="kn">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={VW}, height={VH}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script src="assets/kkrt.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{r3(SD)}" data-width="{VW}" data-height="{VH}">
{audio}
<div id="stage">
{chr(10).join(stage)}
</div>
{chr(10).join(body)}
{topname}
{mark}
{endfade}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  kkBuild(tl);
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    dest = out_dir or song_dir
    os.makedirs(dest, exist_ok=True)
    open(os.path.join(dest, "index.html"), "w", encoding="utf-8").write(page)
    print("wrote", os.path.join(dest, "index.html"), f"{SD:.1f}s", len(stage), "stage layers", len(body), "body layers")


if __name__ == "__main__":
    sd = sys.argv[1]
    if "--short" in sys.argv:
        out = sys.argv[sys.argv.index("--short") + 1]
        plan = json.load(open(os.path.join(sd, "plan.json"), encoding="utf-8"))
        if not os.path.exists(out):
            os.makedirs(out)
        for f in ("hyperframes.json", "meta.json", "package.json"):
            if os.path.exists(os.path.join(sd, f)) and not os.path.exists(os.path.join(out, f)):
                shutil.copy(os.path.join(sd, f), out)
        if os.path.exists(os.path.join(out, "assets")):
            shutil.rmtree(os.path.join(out, "assets"))
        shutil.copytree(os.path.join(sd, "assets"), os.path.join(out, "assets"))
        build(sd, plan["short"], out)
    else:
        build(sd)
