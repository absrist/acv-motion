"""Finish layer for reels (user, 2026-12-19: "overlays, add grain, add more motion graphics").

Run after a builder has written <project>/index.html:
    finish_layer.apply(proj, scenes, leak_cuts=[...], quiet=[...])

Adds to index.html (all under the captions and CTA, z-index 40-41; grain/vignette stay on top):
  - stronger film grain (default 0.11; the 15-18 % cap in working-notes is never passed)
  - a slow-drifting fog texture (E:/Overlays Resource Boy fog, screen blend), dimmed on `quiet` scenes
  - short anamorphic light-leak streaks on chosen cuts (Resource Boy lens flare, screen blend, < 0.5 s)
  - thin corner ticks framing the picture (symmetric about x 540), hidden on `quiet` scenes
Textures are copied into <project>/assets/fx/ (rendered into the film only; never shared on their own).
"""
import pathlib, re, subprocess

FFMPEG = r"C:\Users\ACV\Documents\ACV-CLAUDE-Tools\bin\ffmpeg.exe"
OVL = pathlib.Path(r"E:\Overlays")
FOG = OVL / "Resource Boy - Fog Textures" / "03.jpg"
LEAK = OVL / "Resource Boy - Lens Flare Overlays" / "06.jpg"


def _prep(src, dst, vf):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-vf", vf, "-q:v", "3", str(dst)], check=True)


def apply(proj, scenes, leak_cuts=(), quiet=(), grain=0.11, fog=0.13, fog_src=FOG, leak_src=LEAK):
    proj = pathlib.Path(proj)
    fx = proj / "assets" / "fx"
    _prep(fog_src, fx / "fog.jpg", "scale=2700:-2,format=gray")
    _prep(leak_src, fx / "leak.jpg", "scale=2200:-2")
    idx = proj / "index.html"
    h = idx.read_text(encoding="utf-8")
    if "id=\"fxfog\"" in h:
        raise SystemExit("finish layer already applied: rebuild first")
    dur = float(re.search(r'id="main"[^>]*data-duration="([\d.]+)"', h).group(1))

    h = re.sub(r'(#grain \{[^}]*opacity: )[\d.]+', lambda m: m.group(1) + str(grain), h, count=1)
    css = f"""
      #fxfog {{ position: absolute; left: 0; top: 260px; width: 2700px; height: 1800px; opacity: {fog}; mix-blend-mode: screen; z-index: 40; pointer-events: none; }}
      #fxfog img {{ width: 100%; height: 100%; object-fit: cover; }}
      #fxleak {{ position: absolute; left: -560px; top: 0; width: 2200px; opacity: 0; mix-blend-mode: screen; z-index: 41; pointer-events: none; }}
      #fxframe {{ position: absolute; inset: 0; z-index: 41; pointer-events: none; opacity: 0.42; }}
      #fxframe i {{ position: absolute; width: 44px; height: 44px; border: 0 solid rgba(255,255,255,0.9); }}
      #fxframe .a {{ left: 64px; top: 236px; border-top-width: 2px; border-left-width: 2px; }}
      #fxframe .b {{ right: 64px; top: 236px; border-top-width: 2px; border-right-width: 2px; }}
      #fxframe .c {{ left: 64px; top: 1300px; border-bottom-width: 2px; border-left-width: 2px; }}
      #fxframe .d {{ right: 64px; top: 1300px; border-bottom-width: 2px; border-right-width: 2px; }}
    </style>"""
    h = h.replace("    </style>", css, 1)
    markup = ('      <div id="fxfog"><img src="assets/fx/fog.jpg" alt="" /></div>\n'
              '      <img id="fxleak" src="assets/fx/leak.jpg" alt="" />\n'
              '      <div id="fxframe"><i class="a"></i><i class="b"></i><i class="c"></i><i class="d"></i></div>\n'
              '      <div id="vignette"></div>')
    h = h.replace('      <div id="vignette"></div>', markup, 1)

    js = [f'tl.fromTo("#fxfog", {{ x: 0 }}, {{ x: -1620, duration: {dur}, ease: "none" }}, 0);']
    sc = {s["id"]: (s["start"], s["dur"]) for s in scenes}
    for sid in quiet:
        st, du = sc[sid]
        js.append(f'tl.to("#fxfog", {{ opacity: 0.04, duration: 0.4 }}, {max(st - 0.2, 0):.3f});')
        js.append(f'tl.to("#fxframe", {{ opacity: 0, duration: 0.4 }}, {max(st - 0.2, 0):.3f});')
        if st + du < dur - 0.5:
            js.append(f'tl.to("#fxfog", {{ opacity: {fog}, duration: 0.4 }}, {st + du - 0.2:.3f});')
            js.append(f'tl.to("#fxframe", {{ opacity: 0.42, duration: 0.4 }}, {st + du - 0.2:.3f});')
    ys = [880, 980, 820, 940, 860, 1000]  # streak lands about 170 px below y: keep it under photos and faces
    for k, t in enumerate(leak_cuts):
        y = ys[k % len(ys)]
        js.append(f'tl.fromTo("#fxleak", {{ opacity: 0, x: -260, y: {y} }}, {{ opacity: 0.6, x: 0, duration: 0.18, ease: "power1.out", immediateRender: false }}, {t - 0.12:.3f});')
        js.append(f'tl.to("#fxleak", {{ opacity: 0, x: 220, duration: 0.3, ease: "power1.in" }}, {t + 0.06:.3f});')
    js.append(f'tl.set("#fxleak", {{ opacity: 0 }}, 0);')
    h = h.replace('      window.__timelines["main"] = tl;', "      " + "\n      ".join(js) + '\n      window.__timelines["main"] = tl;', 1)
    idx.write_text(h, encoding="utf-8")
    print(f"finish layer: grain {grain}, fog {fog}, {len(leak_cuts)} light leaks, quiet {list(quiet)}")
