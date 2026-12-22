"""v2 (Mac, 2026-12-22): the same as v1, but the caret follows the text while it is typed.
Veerappan Chapter I, I-09 (3:20-3:45): open loop 1, "How did he know Rajkumar was at the farm that night?"
OVERLAY on a transparent page for Premiere, over CH01_I09_farm_night_plate_v1.mp4 (27 s = 25 s + 1 s handles;
kidnap/farm_motion.py on the cold open's camA farm stills, push 1.02 -> 1.14 toward (0.42, 0.62), rain, TV flicker).
The PC took I-09 from the Mac's list (user, 20 Dec 22:15: "Share with MAC").

The shot list asks for the question "typed into the scene (on the plate, not on a flat card)": it is typed letter by letter
and LIES ON THE WET YARD in front of the farmhouse, in perspective, like a mark on the ground. The ground plane comes
from the farm camera itself (kidnap/build_farm_v1.py CAMS camA: look (5, 3, 2), az 34, tilt 22, dist 76, lens 35,
36 mm sensor), and the text rectangle is world x -17..-1, y -17..-9 m (z 0): open ground, clear of the bush, the palm
and the paths (checked on the still: scratchpad i09_text_gh.jpg, placement "g"). The plate's push moves it with the farm.
Warm white Courier Prime (the film's typewriter face), a faint glow; one thing on screen.

  python -I build_ch01_i09_v2.py   -> ch01-i09-ov/CH01_I09_farm_question_overlay_v1/index.html
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit")); sys.path.insert(0, HERE)
import acv_cards, acv_routes as R  # noqa: E402
from build_fb1_overlays_v1 import CSS as FB_CSS  # noqa: E402

NAME = "CH01_I09_farm_question_overlay_v2"
OUT = os.path.join(HERE, "ch01-i09-ov", NAME)
FPS = 24
N = 27 * FPS
ZOOM, FOCUS = (1.02, 1.14), (0.42, 0.62)            # the plate's farm_motion.py push
LINES = ["How did he know", "Rajkumar was", "at the farm that night?"]
TW, TH, FS, LH, PAD = 1400, 440, 100, 140, 20       # the text plane in its own pixels
RECT = (-17.0, -1.0, -17.0, -9.0)                   # world x0, x1, y0, y1 on the ground (m)
T_TYPE, CPS, LINE_PAUSE, T_OUT = 2.2, 11.0, 0.45, 24.6
CH_W = FS * 0.6                                     # Courier Prime: every letter is 0.6 em wide


def proj(p):
    look, az, tilt, dist, lens = np.array([5.0, 3.0, 2.0]), 34.0, 22.0, 76.0, 35.0
    a, t = math.radians(az), math.radians(tilt)
    fwd = np.array([math.sin(a) * math.cos(t), math.cos(a) * math.cos(t), -math.sin(t)])
    cam = look - fwd * dist
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    f = lens / 36 * 1920
    d = np.array(p, float) - cam; z = d @ fwd
    return 960 + f * (d @ right) / z, 540 - f * (d @ up) / z


def homography(src, dst):
    A = []
    for (u, v), (x, y) in zip(src, dst):
        A += [[u, v, 1, 0, 0, 0, -x * u, -x * v, -x], [0, 0, 0, u, v, 1, -y * u, -y * v, -y]]
    h = np.linalg.svd(np.array(A, float))[2][-1]
    return (h / h[-1]).reshape(3, 3)


def matrix3d():
    x0, x1, y0, y1 = RECT
    dst = [proj((x0, y1, 0)), proj((x1, y1, 0)), proj((x1, y0, 0)), proj((x0, y0, 0))]
    H = homography([(0, 0), (TW, 0), (TW, TH), (0, TH)], dst)
    m = [H[0, 0], H[1, 0], 0, H[2, 0], H[0, 1], H[1, 1], 0, H[2, 1], 0, 0, 1, 0, H[0, 2], H[1, 2], 0, H[2, 2]]
    return "matrix3d(" + ",".join(f"{v:.9g}" for v in m) + ")", dst


def push(f):
    t = f / max(N - 1, 1); t = t * t * (3 - 2 * t)
    z = ZOOM[0] + (ZOOM[1] - ZOOM[0]) * t
    cx = 0.5 + (FOCUS[0] - 0.5) * t; cy = 0.5 + (FOCUS[1] - 0.5) * t
    c = 1.0 / z
    x0 = min(max(cx - c / 2, 0.0), 1.0 - c); y0 = min(max(cy - c / 2, 0.0), 1.0 - c)
    return z, -z * x0 * 1920, -z * y0 * 1080


CSS = f"""
.gq-push {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; will-change: transform; }}
.gq-plane {{ position: absolute; left: 0; top: 0; width: {TW}px; height: {TH}px; transform-origin: 0 0; }}
.gq-line {{ position: absolute; left: {PAD}px; font-family: "Courier Prime"; font-weight: 700; font-size: {FS}px; line-height: {LH}px;
           white-space: pre; color: #F2F0E9; text-shadow: 0 0 10px rgba(255, 236, 205, .30), 0 0 28px rgba(255, 226, 180, .14); }}
.gq-line span {{ opacity: 0; }}
.gq-caret {{ display: inline-block; width: .52em; height: .09em; margin-left: .04em; background: #F2F0E9; vertical-align: -.02em;
            box-shadow: 0 0 10px rgba(255, 236, 205, .35); opacity: 0; }}
"""


def question(gid="q"):
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"
        m3d, _ = matrix3d()
        html = [f'<div class="gq-push" id="{g}"><div class="gq-plane" style="transform:{m3d}">']
        js, t, k = [], t0 + T_TYPE, 0
        for i, line in enumerate(LINES):
            spans = "".join(f'<span id="{g}c{k + j}">{ch}</span>' for j, ch in enumerate(line))
            html.append(f'<div class="gq-line" style="top:{PAD + LH * i}px">{spans}'
                        + (f'<i class="gq-caret" id="{g}k"></i>' if i == len(LINES) - 1 else "") + "</div>")
            for j, ch in enumerate(line):
                js.append(f'tl.set("#{g}c{k + j}", {{opacity: 1}}, {t:.4f});')
                if i == len(LINES) - 1:      # v2: the caret follows the typing (v1 left it waiting at the line's end, far from the text)
                    js.append(f'tl.set("#{g}k", {{opacity: 1, x: {-(len(line) - 1 - j) * CH_W:.2f}}}, {t:.4f});')
                t += 1.0 / CPS * (1.6 if ch in ",?" else 1.0)
            k += len(line); t += LINE_PAUSE
        html.append("</div></div>")
        # caret: on while typing the last line, then blinking slowly (0.5 s on / 0.5 s off) until the fade
        tc = t - LINE_PAUSE
        b = tc
        while b < t0 + T_OUT:
            js.append(f'tl.set("#{g}k", {{opacity: 0}}, {b + 0.5:.4f});')
            js.append(f'tl.set("#{g}k", {{opacity: 1}}, {b + 1.0:.4f});')
            b += 1.0
        js.append(f'tl.to("#{g}", {{opacity: 0, duration: 0.9, ease: "power1.inOut"}}, {t0 + T_OUT:.4f});')
        P = [push(f) for f in range(N)]
        js.append(f"{{ const P = {json.dumps([[round(z, 6), round(x, 3), round(y, 3)] for z, x, y in P], separators=(',', ':'))}; "
                  f"const e = document.getElementById('{g}'); "
                  f"window.__acvT.push({{ t0: {t0:.4f}, n: P.length, fps: {fps}, draw: (k) => {{ const p = P[k]; "
                  "e.style.transform = 'translate(' + p[1] + 'px,' + p[2] + 'px) scale(' + p[0] + ')'; } }); }")
        return "".join(html), js
    return lay


def overlay():
    return [dict(shot="CH01_I09", date=False, pins=[], under=[R.track_runtime()], over=[question()], top=[R.track_kick()])]


if __name__ == "__main__":
    tracks = os.path.join(OUT, "tracks"); os.makedirs(tracks, exist_ok=True)
    json.dump({"frames": N, "pos": {}}, open(os.path.join(tracks, "CH01_I09_track.json"), "w"))
    print("ground quad on the still:", [tuple(round(v) for v in p) for p in matrix3d()[1]])
    path, total = acv_cards.build(overlay(), tracks, OUT, cards_only=True, date=None, fps=FPS,
                                  title=f"Veerappan Chapter I {NAME} (build_ch01_i09_v2.py)",
                                  extra_css=R.CSS + R.theme_css("final") + FB_CSS + CSS)
    print(NAME, "built", round(total, 2), "s")
