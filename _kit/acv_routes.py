"""ACVIO kit: the map grammar drawn over a Blender plate in the Look V1 style (made for Veerappan CH10, 2026-12-18).

Dotted red routes that draw on (a route nobody recorded), a fading start where the direction is unknown, grey
routes for a version no eyewitness report backs, hatched zones (forests named in reports, no spot made public),
route letters, VERSION cards with footnote numbers, small place dots with labels, and the DAY n OF 108 tag.

Each function returns a layer for acv_cards.build(): put it in a scene's "under" list (drawn under the cards: zones,
routes), "over" list (over them: cards, labels) or "top" list (over the date block too: the DAY tag), and pass
extra_css=acv_routes.CSS:

    import acv_cards, acv_routes as R
    ov = json.load(open("<plate>_overlay.json"))        # screen points from blender/veerappan/kidnap/build_region_clay.py
    sc = dict(shot="CH10_S10", date=True, pins=[...],
              under=[R.zone("z", ov["zone"]), R.route("a", ov["routes"]["A"], letter="A")],
              over=[R.card("ca", 640, 236, R.version("A", "his account"), ["about 15 hours on foot to Talavadi"], fn=1),
                    R.place("pt", *ov["pins"]["Talavadi"][:2], "Talavadi", side="left")],
              top=[R.day_tag("DAY 61 OF 108")])
    acv_cards.build([sc], tracks_dir, out_dir, date=("28 September 2000", "1,481 days left"), extra_css=R.CSS)

Points are [x, y, visible] in 1920x1080 pixels; a hidden point (behind a hill) drops its dots. These layers are for
held frames (a still, or a locked-off shot). A moving camera needs per-frame points, as acv_cards does for its pins:
not built yet.
"""
import math

CSS = """
/* acv_routes: map grammar layers (Look V1) */
.mapsvg { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: visible; }
.zone .zsoft { fill: rgba(255,40,25,.035); }
.zone .hl { stroke: #ff3a2a; stroke-width: 1.6; stroke-opacity: .4; }
.zone .zedge { fill: none; stroke: #ff3a2a; stroke-width: 2.4; stroke-linejoin: round; filter: drop-shadow(0 0 4px rgba(255,35,20,.8)); }
.rt circle { fill: #ff4733; }
.rt { filter: drop-shadow(0 0 2px rgba(255,40,25,.95)) drop-shadow(0 0 7px rgba(255,30,20,.55)); }
.rt.grey circle { fill: #a39e94; }
.rt.grey { filter: drop-shadow(0 0 2px rgba(0,0,0,.85)); }
.rl circle { fill: rgba(6,6,6,.92); stroke: #ff3a2a; stroke-width: 2.5; filter: drop-shadow(0 0 5px rgba(255,35,20,.7)); }
.rl text { font-family: "Special Elite"; font-size: 23px; fill: #f4f1ea; text-anchor: middle; dominant-baseline: central; }
.vr { color: #ff5a46; letter-spacing: .08em; }
.fn { font-family: "Courier Prime"; font-weight: 700; font-size: 17px; color: #ff5a46; position: relative; top: -11px; margin-left: 7px; }
.tag.small.dayn .t { font-size: 19px; padding: 5px 10px 4px; letter-spacing: .14em; }
"""


def _resample(pts, spacing):
    """Evenly spaced points along a screen polyline: (x, y, fraction of the length, visible)."""
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])]
    total = sum(seg); out = []; s = spacing / 2; i = 0; acc = 0.0
    while s < total and seg:
        while i < len(seg) - 1 and acc + seg[i] < s:
            acc += seg[i]; i += 1
        f = (s - acc) / seg[i] if seg[i] else 0.0
        a, b = pts[i], pts[i + 1]
        vis = (a[2] if len(a) > 2 else 1) if f < 0.5 else (b[2] if len(b) > 2 else 1)
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, s / total, vis))
        s += spacing
    return out, total


def _smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def route(rid, pts, start=0.6, dur=2.0, spacing=14.0, r=3.4, fade=0.3, grey=False, letter=None, letter_at=0.5):
    """Dotted route that draws on from its first point. fade = the share of the length that fades in at the start
    (the direction is unknown there); 0 for a route whose start is on record. letter = route letter on the line."""
    def lay(sid, t0, fps):
        dots, _ = _resample(pts, spacing)
        cs = []
        for x, y, f, vis in dots:
            if not vis:
                continue
            o = 1.0 if (fade <= 0 or f >= fade) else max(0.05, _smooth(f / fade))
            cs.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" data-o="{o:.3f}" style="opacity:0"/>')
        gid = f"{sid}{rid}"
        html = (f'<svg class="mapsvg" viewBox="0 0 1920 1080"><g class="rt{" grey" if grey else ""}" id="{gid}">' + "".join(cs) + "</g>")
        js = [f'tl.to("#{gid} circle", {{opacity: (i, el) => +el.getAttribute("data-o"), duration: 0.16, ease: "none", '
              f'stagger: {dur / max(len(cs), 1):.5f}}}, {t0 + start:.4f});']
        if letter:
            lx, ly = next(((x, y) for x, y, f, v in dots if f >= letter_at), dots[-1][:2])
            html += (f'<g class="rl" id="{gid}l" style="opacity:0"><circle cx="{lx:.1f}" cy="{ly:.1f}" r="17"/>'
                     f'<text x="{lx:.1f}" y="{ly + 1:.1f}">{letter}</text></g>')
            js.append(f'tl.to("#{gid}l", {{opacity: 1, duration: 0.3, ease: "power1.out"}}, {t0 + start + dur * letter_at:.4f});')
        return html + "</svg>", js
    return lay


def zone(zid, rings, start=0.2, dur=0.8, hatch=14, angle=-38):
    """Hatched zone with a thin neon edge: rings = outlines in screen points (Blender drapes them on the terrain)."""
    def lay(sid, t0, fps):
        d = " ".join("M " + " L ".join(f"{p[0]:.1f} {p[1]:.1f}" for p in ring) + " Z" for ring in rings)
        gid = f"{sid}{zid}"
        html = (f'<svg class="mapsvg zone" id="{gid}" viewBox="0 0 1920 1080" style="opacity:0"><defs>'
                f'<pattern id="{gid}h" width="{hatch}" height="{hatch}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})">'
                f'<line x1="0" y1="0" x2="0" y2="{hatch}" class="hl"/></pattern></defs>'
                f'<path d="{d}" class="zsoft"/><path d="{d}" fill="url(#{gid}h)"/><path d="{d}" class="zedge"/></svg>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: {dur}, ease: "power1.out"}}, {t0 + start:.4f});']
    return lay


def version(letter, who):
    """Head line of a VERSION card: the letter in red, then who says it."""
    return f'<span class="vr">VERSION {letter}</span> &middot; {who}'


def card(cid, x, y, head, rows=(), fn=None, start=2.9, small=True):
    """Typewriter card (black box, rough white edge): a head line, indented rows, an optional red footnote number."""
    def lay(sid, t0, fps):
        fnh = f'<span class="fn">{fn}</span>' if fn else ""
        rr = "".join(f'<div class="row sub"><div class="edge"></div><span class="t">{t}</span></div>' for t in rows)
        gid = f"{sid}{cid}"
        html = (f'<div class="tag{" small" if small else ""}" id="{gid}" style="left:{x}px;top:{y}px;opacity:0">'
                f'<div class="row"><div class="edge"></div><span class="t">{head}{fnh}</span></div>{rr}</div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.45, ease: "power2.out"}}, {t0 + start:.4f});']
    return lay


def place(pid, x, y, text, side="right", start=2.2):
    """Small red neon dot for a place on record, its name beside it (no lead line)."""
    def lay(sid, t0, fps):
        pos = "left:18px" if side == "right" else "right:18px"
        gid = f"{sid}{pid}"
        html = (f'<div class="pin" id="{gid}" style="transform:translate({x:.1f}px,{y:.1f}px);opacity:0"><div class="mk small"></div>'
                f'<div class="tag small" style="{pos};top:-21px"><div class="row"><div class="edge"></div><span class="t">{text}</span></div></div></div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + start:.4f});']
    return lay


def label(lid, x, y, text, rows=(), start=1.0):
    """Tag centred on a point, no marker (an area's name)."""
    def lay(sid, t0, fps):
        rr = "".join(f'<div class="row sub"><div class="edge"></div><span class="t">{t}</span></div>' for t in rows)
        gid = f"{sid}{lid}"
        html = (f'<div class="pin" id="{gid}" style="transform:translate({x:.1f}px,{y:.1f}px);opacity:0"><div class="tag small ctr mid">'
                f'<div class="row"><div class="edge"></div><span class="t">{text}</span></div>{rr}</div></div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.5, ease: "power1.out"}}, {t0 + start:.4f});']
    return lay


def day_tag(text, x=74, y=184):
    """The chapter's second clock (DAY n OF 108), a smaller tag under the days-left box. Put it in "top"."""
    def lay(sid, t0, fps):
        return (f'<div class="tag small dayn" style="left:{x}px;top:{y}px"><div class="row"><div class="edge"></div>'
                f'<span class="t">{text}</span></div></div>'), []
    return lay
