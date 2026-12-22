"""Veerappan CH10 S08 v2 (10 s), mission 2: "24 km on foot" (2026-12-20, PC). The OVERLAY, on a transparent page.

CH10 redo brief v2, 5.2. Frontline (2 Sep 2000): the August hideout was only about 8 km from the main road, but the gang
walked Gopal about 24 km in zigzags. The contrast between the long gold zigzag and the short straight line is the
graphic. The zigzag's shape is an illustration (the record gives the distances, not the path or the camp's place): no
place names on it.

Plate: scripts/prep_veer_s08_v2.py (the Mac's top-down 4K still of our forest, contours and a 1 km survey grid through the
plate's own camera, a push 1.00 -> 1.05 sine in-out over 10 s). This page carries the same push on everything tied to
the ground, so the two line up in Premiere. The road is the real NH 948 line from the stage data, projected through the
plate camera (checked against the Mac's measured road: x 195 / 310 px at the top / middle). The camp is 8 km due east of
the start on the ground (170.5 px a km at frame 0).

  python -I build_ch10_s08_v2.py   -> ch10-s08-v2/index.html; then render --format mov (ProRes 4444 alpha)
Timing: 0-2 the lines come up in the plate, the road draws; 2-5 the zigzag draws, the counter runs to 24 km; 5-7 the
camp ring; 7-9 the straight line snaps in with km ticks; 9-10 "8 km from the road", hold.
"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit"))
import acv_cards, acv_routes as R  # noqa: E402

PROJ = os.path.join(HERE, "ch10-s08-v2")
FPS = 24
GEO = json.load(open(os.path.join(PROJ, "geometry.json")))
SECS = GEO["secs"]; Z0, Z1 = GEO["zoom"]
A = tuple(GEO["A"]); B = tuple(GEO["B"]); PXKM = GEO["px_per_km"]
ZS, ZD = 2.0, 3.0          # the zigzag draws from 2 s for 3 s

CSS = """
.pushg { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 960px 540px; will-change: transform; }
.ecard.place { padding: 11px 18px 10px; white-space: nowrap; transform: translate(-50%, -50%); }
.ecard.place .et { font-size: 30px; }
.svgfull { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: visible; }
"""


def zigzag(seed=5, halves=16):
    """the walk from A to B as a simple, uneven sine (user, 20 Dec: "Make the curves simple, not complicated. Maybe just
    simple uneven sine waves"): smooth half-waves of slightly different widths and heights, alternating sides,
    3 times as long as the straight line (24 km against 8), the swings below the line kept clear of the farm clearing."""
    rnd = random.Random(seed)
    L0 = math.hypot(B[0] - A[0], B[1] - A[1]); dx, dy = (B[0] - A[0]) / L0, (B[1] - A[1]) / L0; nx, ny = -dy, dx
    ws = [rnd.uniform(0.6, 1.4) for _ in range(halves)]
    ws = [w / sum(ws) for w in ws]
    hs = [rnd.uniform(0.62, 1.25) for _ in range(halves)]
    hs[0] *= 0.7; hs[-1] *= 0.7                                   # a gentle start at the road and arrival at the camp

    def build(amp):
        pts, t0 = [], 0.0
        for i, (w, h) in enumerate(zip(ws, hs)):
            side = 1 if i % 2 == 0 else -1
            hh = h * amp
            if side < 0 and A[0] + dx * L0 * (t0 + w / 2) < 900:
                hh = min(hh, 100.0 * h)                               # clear of the clearing (y about 560 and lower)
            for k in range(0 if i == 0 else 1, 25):
                u = k / 24; t = t0 + w * u; off = side * hh * math.sin(math.pi * u)
                pts.append((A[0] + dx * L0 * t + nx * off, A[1] + dy * L0 * t + ny * off))
            t0 += w
        return pts

    L = lambda q: sum(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(q[:-1], q[1:]))
    lo, hi = 10.0, 400.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if L(build(mid)) < 3 * L0 else (lo, mid)
    q = build((lo + hi) / 2)
    ys = [v[1] for v in q]
    print(f"walk {L(q):.0f} px for {L0:.0f} px straight ({L(q) / L0:.2f}x), amplitude {(lo + hi) / 2:.0f} px, y {min(ys):.0f}-{max(ys):.0f}")
    return q


def pushed(gid, layers):
    """wrap layers tied to the ground in one group that carries the plate's push (GSAP sine.inOut = the plate's curve)."""
    def lay(sid, t0, fps):
        hs, js = [], []
        for l in acv_cards.pick(layers):          # split overlays: only this kind's layers
            r = l(sid, t0, fps); hs.append(r[0]); js += r[1]
        g = f"{sid}{gid}"
        js.append(f'tl.fromTo("#{g}", {{scale: {Z0}}}, {{scale: {Z1}, duration: {SECS}, ease: "sine.inOut", force3D: true}}, {t0:.4f});')
        return f'<div class="pushg" id="{g}">' + "".join(hs) + "</div>", js
    return lay


def road_line(lid, pts, start, dur=1.0):
    """the real road, a restrained grey line drawn over it."""
    def lay(sid, t0, fps):
        g = f"{sid}{lid}"
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:]))
        html = (f'<svg class="svgfull" viewBox="0 0 1920 1080"><path id="{g}" d="{d}" fill="none" stroke="#C9C8C1" stroke-width="3.2" '
                f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.0f} {L:.0f}" stroke-dashoffset="{L:.0f}" opacity=".78" '
                f'style="filter:drop-shadow(0 0 2px rgba(0,0,0,.9)) drop-shadow(0 0 6px rgba(0,0,0,.5))"/></svg>')
        return html, [f'tl.to("#{g}", {{attr: {{"stroke-dashoffset": 0}}, duration: {dur}, ease: "power2.inOut"}}, {t0 + start:.4f});']
    return lay


def camp_ring(lid, x, y, start):
    """the camp: a small teal ring that settles with one soft pulse."""
    def lay(sid, t0, fps):
        g = f"{sid}{lid}"
        html = (f'<svg class="svgfull" viewBox="0 0 1920 1080" id="{g}" style="opacity:0">'
                f'<g style="filter:drop-shadow(0 0 3px rgba(111,201,187,.9)) drop-shadow(0 0 9px rgba(57,127,120,.6))">'
                f'<circle id="{g}p" cx="{x:.1f}" cy="{y:.1f}" r="13" fill="none" stroke="#6FC9BB" stroke-width="1.4" opacity="0"/>'
                f'<circle id="{g}r" cx="{x:.1f}" cy="{y:.1f}" r="13" fill="rgba(57,127,120,.18)" stroke="#8FE0D2" stroke-width="2.4"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="#E8FFF9"/></g></svg>')
        js = [f'tl.to("#{g}", {{opacity: 1, duration: 0.35, ease: "power1.out"}}, {t0 + start:.4f});',
              f'tl.fromTo("#{g}r", {{attr: {{r: 4}}}}, {{attr: {{r: 13}}, duration: 0.6, ease: "back.out(2)"}}, {t0 + start:.4f});',
              f'tl.fromTo("#{g}p", {{attr: {{r: 13}}, opacity: 0.9}}, {{attr: {{r: 34}}, opacity: 0, duration: 1.4, ease: "power1.out"}}, {t0 + start + 0.3:.4f});']
        return html, js
    return lay


def straight(lid, start, dur=0.55):
    """the straight 8 km, cream, end ticks and a tick every km; it snaps in."""
    def lay(sid, t0, fps):
        g = f"{sid}{lid}"
        L = math.hypot(B[0] - A[0], B[1] - A[1]); ux, uy = (B[0] - A[0]) / L, (B[1] - A[1]) / L; nx, ny = -uy, ux
        ticks = []
        for k in range(8):                                   # no end tick at the camp: the red pin marks that end
            px, py = A[0] + ux * L * k / 8, A[1] + uy * L * k / 8
            h = 16 if k in (0, 8) else 7
            ticks.append(f'<path class="tk" d="M {px - nx * h:.1f} {py - ny * h:.1f} L {px + nx * h:.1f} {py + ny * h:.1f}" style="opacity:0"/>')
        html = (f'<svg class="svgfull" viewBox="0 0 1920 1080" id="{g}" style="opacity:0">'
                f'<g stroke="#F2F0E9" stroke-linecap="round" style="filter:drop-shadow(0 0 2px rgba(0,0,0,.95)) drop-shadow(0 0 7px rgba(242,240,233,.30))">'
                f'<path id="{g}l" d="M {A[0]:.1f} {A[1]:.1f} L {B[0] - ux * 9:.1f} {B[1] - uy * 9:.1f}" stroke-width="2.6" stroke-dasharray="{L:.0f} {L:.0f}" stroke-dashoffset="{L:.0f}"/>'
                f'<g stroke-width="2.2">{"".join(ticks)}</g></g></svg>')
        js = [f'tl.set("#{g}", {{opacity: 1}}, {t0 + start:.4f});',
              f'tl.to("#{g}l", {{attr: {{"stroke-dashoffset": 0}}, duration: {dur}, ease: "power3.out"}}, {t0 + start:.4f});',
              f'tl.to("#{g} .tk", {{opacity: 1, duration: 0.12, stagger: {dur / 8:.3f}, ease: "none"}}, {t0 + start + 0.05:.4f});']
        return html, js
    return lay


def pcard(lid, x, y, title, start):
    """a map title as ONE box card, centred on (x, y)."""
    def lay(sid, t0, fps):
        g = f"{sid}{lid}"
        html = f'<div class="ecard place" id="{g}" style="left:{x:.1f}px;top:{y:.1f}px;opacity:0"><div class="et">{title}</div></div>'
        return html, [f'tl.to("#{g}", {{opacity: 1, duration: 0.45, ease: "power1.out"}}, {t0 + start:.4f});']
    return lay


def km_counter(start, dur, km=24):
    """the top-right neon line counts up with the zigzag's head (the route's own easing)."""
    rv = R._ease_keys([(start, 0.0), (start + dur, 1.0)])

    def lay(sid, t0, fps):
        n = int(round(SECS * fps))
        js = [f"{{ const e = document.querySelector('.tag.days .t'); const rv = {rv}; "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: {n}, fps: {fps}, draw: (k, lt) => {{ e.textContent = Math.round(rv(lt) * {km}) + ' KM ON FOOT'; }} }}); }}"]
        return "", js
    return lay


def build():
    zz = zigzag()
    road = [tuple(p) for p in GEO["road"]]
    ry = 250.0                                           # the road's card: beside the road, below the date
    rx = min(road, key=lambda p: abs(p[1] - ry))[0]
    mid = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    ZB = max(q[1] for q in zz if abs(q[0] - mid[0]) < 220)          # the walk's lowest point under the card
    sc = dict(shot="CH10_S08", date=True, pins=[],
              under=[R.track_runtime(),
                     pushed("pg", [road_line("rd", road, 0.4),
                                   R.route("rz", zz, start=ZS, dur=ZD, fade=0.0, glow_px=16.0),
                                   straight("st", 7.0),
                                   R.beacon("cp", B[0], B[1], start=5.0, until=10.0)])],   # the camp: our red pulsing pin
                                   # (user, 20 Dec 18:50: "red dot pulsing for pins. Use that. Same theme everywhere")
              over=[pushed("pc", [pcard("lr", rx + 118, ry, "The road", 1.0),
                                  pcard("lc", B[0], B[1] + 66, "The camp", 5.4),
                                  pcard("lk", mid[0], ZB + 58, "8 km from the road", 8.4)])],
              top=[km_counter(ZS, ZD), R.track_kick()])
    tracks = os.path.join(PROJ, "tracks"); os.makedirs(tracks, exist_ok=True)
    json.dump({"frames": int(round(SECS * FPS)), "pos": {}}, open(os.path.join(tracks, "CH10_S08_track.json"), "w"))
    path, total = acv_cards.build([sc], tracks, PROJ, cards_only=True, date=("16&ndash;24 August 2000", "0 KM ON FOOT"), fps=FPS,
                                  title="Veerappan CH10_S08 v2, 24 km on foot (build_ch10_s08_v2.py)",
                                  extra_css=R.CSS + R.theme_css("final") + CSS)
    print("S08 v2 built", round(total, 2), "s ->", path)


if __name__ == "__main__":
    build()
