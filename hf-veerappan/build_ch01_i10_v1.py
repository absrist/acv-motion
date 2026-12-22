"""Veerappan I-10 and FB1-S10: the DATE overlays for the flashback switch (Mac, 2026-12-22). Film Bible 01, flashback rule 4:
"the date rolls back with the sound of a cassette rewinding; coming back, a PLAY click". Same gold date slot as every shot,
so I-10's last frame (1934) hands over to FB1-S01's own "1934" and FB1-S10 picks up 1990 where the killings map ends.
  python -I build_ch01_i10_v1.py  -> ch01-i10-ov/<name>/index.html
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit")); sys.path.insert(0, HERE)
import acv_cards, acv_routes as R  # noqa: E402
from build_fb1_overlays_v1 import CSS  # noqa: E402
FPS = 24


def roll(gid, n, a, b, t0r, t1r, t_in):
    def lay(sid, t0, fps):
        g = f"{sid}{gid}"; V = []
        for f in range(n):
            u = min(max((f / fps - t0r) / (t1r - t0r), 0), 1); u = u * u * (3 - 2 * u); V.append(str(int(round(a + (b - a) * u))))
        html = f'<div class="dateback"></div><div class="fbn" id="{g}n" style="opacity:{0 if t_in else 1}">{a}</div>'
        js = ([f'tl.to("#{g}n", {{opacity: 1, duration: 0.6, ease: "power1.out"}}, {t0 + t_in:.4f});'] if t_in else []) + [
            f"{{ const V = {json.dumps(V, separators=(',', ':'))}; const e = document.getElementById('{g}n'); "
            f"window.__acvT.push({{ t0: {t0:.4f}, n: V.length, fps: {fps}, draw: (k) => {{ e.textContent = V[k]; }} }}); }}"]
        return html, js
    return lay


JOBS = {"CH01_I10_rewind_overlay_v1": ("CH01_I10", 17 * FPS, dict(a=2000, b=1934, t0r=7.2, t1r=14.8, t_in=1.5)),
        "FB1_S10_play_overlay_v1": ("FB1_S10", 12 * FPS, dict(a=1990, b=2000, t0r=1.0, t1r=5.0, t_in=0))}
for name, (shot, n, k) in JOBS.items():
    proj = os.path.join(HERE, "ch01-i10-ov", name); tr = os.path.join(proj, "tracks"); os.makedirs(tr, exist_ok=True)
    json.dump({"frames": n, "pos": {}}, open(os.path.join(tr, shot + "_track.json"), "w"))
    sc = dict(shot=shot, date=False, pins=[], under=[R.track_runtime(), roll("yr", n, **k)], over=[], top=[R.track_kick()])
    _, total = acv_cards.build([sc], tr, proj, cards_only=True, date=None, fps=FPS, title=f"Veerappan {name} (build_ch01_i10_v1.py)", extra_css=R.CSS + R.theme_css("final") + CSS)
    print(name, "built", round(total, 2), "s")
