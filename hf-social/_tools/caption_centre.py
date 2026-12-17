"""Measure every caption line of a built reel to the pixel and centre it exactly on x 540 (user, 2026-12-17:
"Check the alignment, its not correctly in the middle. Be very precise. Symmetrical.").

How: copies the project's captions to a debug version (glass pill solid red, words solid green), takes a HyperFrames
snapshot in the middle of every caption line, restores the real captions, then measures in each frame:
  - pill centre (red+green box) vs the frame centre (539.5 = between pixels 539 and 540 of 1080)
  - text ink centre (green) vs the frame centre  -> per-line nudge written to caption_nudges/<reel>.json
  - vertical: cap/x-height centre vs the pill's middle
Run it, rebuild the reel (the builder reads the nudges), run it again with --check until every line is within 1 px.

Use: python -I caption_centre.py <project dir> <reel name> [--check]
"""
import json, pathlib, re, shutil, subprocess, sys, os

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).parent
CLI = "C:/Users/ACV/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
CX = 539.5
DEBUG_CSS = (".lg{background:#ff0000 !important;box-shadow:none !important;backdrop-filter:none !important;"
             "-webkit-backdrop-filter:none !important}.lg::before{display:none !important}"
             ".cw{background:none !important;color:#00ff00 !important;-webkit-text-fill-color:#00ff00 !important}")


def measure(proj):
    cap = proj / "compositions" / "captions.html"
    keep = cap.read_text(encoding="utf-8")
    texts = [html_unescape(t) for t in re.findall(r'data-text="([^"]*)"', keep)]
    ls = [float(x) for x in re.findall(r'data-ls="([\d.]+)"', keep)]
    le = [float(x) for x in re.findall(r'data-le="([\d.]+)"', keep)]
    at = [round(min(a + 0.35, (a + b) / 2), 2) for a, b in zip(ls, le)]
    out = proj / "snaps" / "_centre"
    shutil.rmtree(out, ignore_errors=True)
    try:
        cap.write_text(keep.replace("</style>", DEBUG_CSS + "</style>", 1), encoding="utf-8")
        env = dict(os.environ, HYPERFRAMES_TELEMETRY_DISABLED="1")
        subprocess.run(["node", CLI, "snapshot", "--at", ",".join(map(str, at)), "--no-end", "-o", str(out)],
                       cwd=proj, env=env, check=True, capture_output=True)
    finally:
        cap.write_text(keep, encoding="utf-8")
    frames = sorted(out.glob("frame-*.png"), key=lambda p: int(p.name.split("-")[1]))
    rows = []
    for txt, f in zip(texts, frames):
        a = np.asarray(Image.open(f).convert("RGB")).astype(int)
        R, G, B = a[..., 0], a[..., 1], a[..., 2]
        red = (R > 200) & (G < 60) & (B < 60)
        grn = (G > 150) & (R < 120) & (B < 120)
        py, px = np.where(red | grn)
        gy, gx = np.where(grn)
        if len(px) < 100 or len(gx) < 20:
            rows.append((txt, None, None, None)); continue
        dens = grn.sum(1)
        base = max(r for r in range(len(dens)) if dens[r] > 0.35 * dens.max())
        pill_c = (px.min() + px.max()) / 2
        text_c = (gx.min() + gx.max()) / 2
        v_off = (gy.min() + base) / 2 - (py.min() + py.max()) / 2
        rows.append((txt, pill_c - CX, text_c - CX, v_off))
    return rows


def html_unescape(s):
    import html
    return html.unescape(s)


def main():
    proj, name = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
    check = "--check" in sys.argv
    rows = measure(proj)
    nf = HERE / "caption_nudges" / f"{name}.json"
    nud = json.loads(nf.read_text()) if nf.exists() else {}
    worst = 0
    for txt, p, t, v in rows:
        if p is None:
            print(f"  ?? not found: {txt}"); continue
        worst = max(worst, abs(p), abs(t))
        print(f"  pill {p:+5.1f}  text {t:+5.1f}  vert {v:+5.1f}   {txt}")
        if not check and abs(t) >= 0.5:
            nud[txt] = round((nud.get(txt, 0) - t) * 2) / 2
    print(f"worst horizontal error: {worst:.1f} px over {len(rows)} lines")
    if not check:
        nf.parent.mkdir(exist_ok=True)
        nf.write_text(json.dumps(nud, indent=1, ensure_ascii=False), encoding="utf-8")
        print("nudges ->", nf)
    return 0 if worst <= 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())
