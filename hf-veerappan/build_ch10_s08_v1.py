"""Veerappan CH10 S08 (10 s): mission 2, the zigzag. Frontline (2 Sep 2000): the August hideout was only about 8 km
from the main road, but the gang walked Gopal about 24 km in zigzags, some 5 km of it bent double under thorn
bushes. An explanation on dark ground, not a map (route plan v1): the zigzag draws with a km counter, then the
straight 8 km line snaps in beneath it. ChatGPT's look (gpt theme), same kit as the other CH10 shots.

  python -I build_ch10_s08_v1.py        -> ch10-gpt/S08/index.html (+ a plain dark background video)
Then snapshot and render from ch10-gpt/S08. Footnote numbers are placeholders.
"""
import json, math, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_ch10_gpt_v1 import R, G, acv_cards, FPS  # noqa: E402

SECS = 10.0
X0, X1, YZ = 360.0, 1560.0, 580.0        # the road (left) and the camp (right): 1200 px = 8 km
YS = 920.0                                # the straight line, beneath
Z0, ZD = 0.9, 5.3                         # the zigzag draws from Z0 for ZD seconds


def zigzag(seed=11, teeth=12):
    """an uneven path from the road to the camp, 3 times as long as the straight line (24 km against 8)."""
    rnd = random.Random(seed)
    base = []
    for i in range(teeth * 2 + 1):
        x = X0 + (X1 - X0) * i / (teeth * 2) + (rnd.uniform(-26, 26) if 0 < i < teeth * 2 else 0)
        s = 0 if i in (0, teeth * 2) else (1 if i % 2 else -1) * rnd.uniform(0.4, 1.0)
        base.append((x, s))

    def build(A):
        pts = [(x, YZ + s * A) for x, s in base]
        for _ in range(3):                                   # Chaikin: round the corners
            q = [pts[0]]
            for a, b in zip(pts[:-1], pts[1:]):
                q += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
            pts = q + [pts[-1]]
        return pts

    L = lambda p: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p[:-1], p[1:]))
    lo, hi = 10.0, 400.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if L(build(mid)) < 3 * (X1 - X0) else (lo, mid)
    p = build((lo + hi) / 2)
    print(f"zigzag {L(p):.0f} px for {X1 - X0:.0f} px straight ({L(p) / (X1 - X0):.2f}x), amplitude {(lo + hi) / 2:.0f} px")
    return p


def counter(cid, x, y, start, dur, km=24):
    """the km count that runs with the zigzag's head (same easing as the line)."""
    rv = R._ease_keys([(start, 0.0), (start + dur, 1.0)])

    def lay(sid, t0, fps):
        gid = f"{sid}{cid}"
        html = (f'<div id="{gid}" style="position:absolute;left:{x}px;top:{y}px;transform:translateX(-50%);opacity:0;'
                f'font-family:\'Courier Prime\';font-weight:700;font-size:64px;letter-spacing:.04em;color:#FFB547;white-space:nowrap;'
                f'text-shadow:0 0 6px rgba(255,181,71,.7),0 0 22px rgba(244,163,64,.45)"><span id="{gid}n">0</span> km</div>')
        n = int(round(SECS * fps))
        js = [f"{{ const e = document.getElementById('{gid}n'); const rv = {rv}; "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: {n}, fps: {fps}, draw: (k, lt) => {{ e.textContent = Math.round(rv(lt) * {km}); }} }}); }}",
              f'tl.to("#{gid}", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + start - 0.3:.4f});']
        return html, js
    return lay


def straight(lid, y, start, dur=0.35):
    """the straight line from the road to the camp, cream, with end ticks; it snaps in."""
    def lay(sid, t0, fps):
        gid = f"{sid}{lid}"
        L = X1 - X0
        html = (f'<svg class="mapsvg" id="{gid}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0">'
                f'<g style="filter:drop-shadow(0 0 3px rgba(0,0,0,.9)) drop-shadow(0 0 8px rgba(232,229,220,.35))" stroke="#e8e5dc" stroke-linecap="round">'
                f'<path id="{gid}p" d="M {X0} {y} L {X1} {y}" stroke-width="4" stroke-dasharray="{L} {L}" stroke-dashoffset="{L}"/>'
                f'<path d="M {X0} {y - 16} L {X0} {y + 16} M {X1} {y - 16} L {X1} {y + 16}" stroke-width="3"/></g></svg>')
        js = [f'tl.set("#{gid}", {{opacity: 1}}, {t0 + start:.4f});',
              f'tl.to("#{gid}p", {{attr: {{"stroke-dashoffset": 0}}, duration: {dur}, ease: "power3.out"}}, {t0 + start:.4f});']
        return html, js
    return lay


def road_mark(lid, start):
    """the main road at the start: a short pale road running north-south through the start point."""
    def lay(sid, t0, fps):
        gid = f"{sid}{lid}"
        html = (f'<svg class="mapsvg" id="{gid}" viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0">'
                f'<path d="M {X0 - 18} {YZ - 210} C {X0 - 6} {YZ - 90}, {X0 + 6} {YZ + 80}, {X0 - 10} {YZ + 210}" fill="none" stroke="#d9d5cc" '
                f'stroke-width="7" stroke-linecap="round" opacity=".55" style="filter:drop-shadow(0 0 4px rgba(0,0,0,.8))"/></svg>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.5, ease: "power1.out"}}, {t0 + start:.4f});']
    return lay


def build(proj):
    media = os.path.join(proj, "assets", "media"); os.makedirs(media, exist_ok=True)
    bg = os.path.join(media, "CH10_S08_v1.mp4")
    if not os.path.exists(bg):          # dark forest-green ground (#102D27, darker), the kit adds grade, vignette and grain
        subprocess.run([G._ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0a1a16:s=1920x1080:r={FPS}:d={SECS}",
                        "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "14", bg], check=True)
    zz = zigzag()
    ring = [(X1 + 30 * math.cos(a / 24 * 2 * math.pi), YZ + 30 * math.sin(a / 24 * 2 * math.pi)) for a in range(24)]
    sc = dict(shot="CH10_S08", date=True, pins=[],
              under=[R.track_runtime(),
                     road_mark("rm", 0.3),
                     R.zone("zc", [ring], start=0.5, dur=0.6),
                     R.route("rz", zz, start=Z0, dur=ZD, fade=0.0, glow_px=18.0),
                     straight("rs", YS, start=6.6)],
              over=[R.label("lr", X0, YZ + 250, "the road", start=0.4),
                    R.label("lc", X1 + 128, YZ, "the camp", start=0.6),
                    counter("ck", 960, 150, Z0, ZD),
                    R.label("lz", 960, 256, "on foot, in zigzags", start=Z0 + 0.2),
                    R.label("ls", 960, YS - 52, "8 km from the road", start=6.8),
                    R.label("lb", 960, 256 + 52, "about 5 km of it bent double under thorn bushes", start=7.8)],
              top=[R.track_kick()])
    tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
    n = int(round(SECS * FPS))
    json.dump({"frames": n, "pos": {}}, open(os.path.join(tracks, "CH10_S08_track.json"), "w"))
    path, total = acv_cards.build([sc], tracks, proj, date=("16&ndash;24 August 2000", "MISSION 2 OF 6"), fps=FPS,
                                  title="Veerappan CH10_S08, the zigzag (build_ch10_s08_v1.py)",
                                  extra_css=R.CSS + R.theme_css("gpt"))
    print("S08 built", round(total, 2), "s")


if __name__ == "__main__":
    build(os.path.join(HERE, "ch10-gpt", "S08"))
