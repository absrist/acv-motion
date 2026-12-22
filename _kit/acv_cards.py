"""ACVIO kit: name cards that follow points tracked in Blender, built as a HyperFrames page (Look V1 style).

Reuse this for any film instead of writing a new card builder (user's library rule, 2026-12-18).

    import sys, os; sys.path.insert(0, "<...>/ACV-CLAUDE-Tools/motion/_kit"); import acv_cards
    acv_cards.build(SCENES, tracks_dir, out_dir, cards_only=False, date=("18 January 1952", "19,267 days left"))

SCENES: one dict per shot, in film order:
    dict(shot="CH01_S02_forest_push", ver="v2", date=True, pins=[
        dict(a="KARNATAKA", kind="state", text="KARNATAKA", win=(10, 288), dy=0),   # tag centred on the point
        dict(a="Gopinatham", kind="mk", text="Gopinatham", win=(24, 288)),           # red neon marker + lead + tag
        dict(a="Hogenakkal", kind="mk", small=True, text="Hogenakkal", win=(20, 288)),
        dict(a="Kaveri_c", kind="ptr", text="Kaveri river", sub="the state border", win=(30, 288)),  # dot + pointer line
        dict(a="farm", kind="mk", text="Gajanur", sub=["Rajkumar's farm", "28 Sep, about 5 pm"], align="right", win=(63, 120)),
    ])                                                       # sub may be a list; align="right" hangs an mk tag left of its lead
  a    = the point's name in <tracks_dir>/<shot>_track.json (written by blender/veerappan/shots.py in "track" mode:
         {"frames": n, "pos": {"1": {"Gopinatham": [x, y, visible], ...}, ...}}, x/y in 1920x1080 pixels)
  win  = first and last frame the card may show; it also hides near the frame edge and when the point is hidden.
  ver  = which render of the shot the comp plays: assets/media/<shot>_<ver>.mp4 (default v1).
cards_only=True writes a transparent page with only the cards and the date (no footage, grade, dust or grain), for a
ProRes 4444 overlay: render it with  npx hyperframes render --format mov -o renders/<name>.mov --fps 24

Built in (both found on Veerappan CH01, 2026-12-18): each frame's position is set half a frame early (setting it at
the rounded frame time made cards stutter), and each card is its own GPU layer (will-change + force3D), so it moves
in sub-pixel steps with the map. Measured shake after both: 0.01-0.05 px.
"""
import json, re, os, shutil

KIT = os.path.dirname(os.path.abspath(__file__))
LOOK = os.path.join(KIT, "look-v1")


def _copy_kit(out_dir):
    os.makedirs(os.path.join(out_dir, "assets", "media"), exist_ok=True)
    for f in ("grain.png", "dust.png"):
        shutil.copy2(os.path.join(LOOK, f), os.path.join(out_dir, "assets", f))
    if not os.path.exists(os.path.join(out_dir, "assets", "fonts")):
        shutil.copytree(os.path.join(LOOK, "fonts"), os.path.join(out_dir, "assets", "fonts"))
    for f in ("hyperframes.json", "package.json"):
        shutil.copy2(os.path.join(LOOK, f), os.path.join(out_dir, f))


def _pin_html(pid, p, tr, n):
    subs = p.get("sub") or []          # one line, or a list of lines
    subs = [subs] if isinstance(subs, str) else subs
    ral = p.get("align") == "right"    # mk only: the tag hangs to the left of its lead (rows aligned right)
    rs = ' style="margin-left:auto;margin-right:0"' if ral else ""
    sub = "".join(f'<div class="row sub"{rs}><div class="edge"></div><span class="t">{t}</span></div>' for t in subs)
    if p["kind"] == "mk":
        small = " small" if p.get("small") else ""
        L = 64 if p.get("small") else 76
        top = (34 if not small else 10) + L
        return (f'<div class="pin" id="{pid}"><div class="mk{small}" style="left:0;top:0"></div>'
                f'<div class="lead" style="left:-1px;top:{34 if not small else 10}px;height:{L}px"></div>'
                f'<div class="tag{" small" if small else ""}{"" if ral else " ctr"}" style="{"right:-12px;" if ral else ""}top:{top}px">'
                f'<div class="row"{rs}><div class="edge"></div><span class="t">{p["text"]}</span></div>{sub}</div></div>')
    if p["kind"] == "state":
        return (f'<div class="pin" id="{pid}"><div class="tag ctr mid" style="top:{p.get("dy", 0)}px">'
                f'<div class="row"><div class="edge"></div><span class="t">{p["text"]}</span></div></div></div>')
    xs_ = [tr["pos"][str(f)][p["a"]][0] for f in range(p["win"][0], min(p["win"][1], n) + 1)]
    flip = sum(xs_) / max(len(xs_), 1) > 1300   # point left when the point sits on the right of the frame
    if flip:
        return (f'<div class="pin" id="{pid}"><svg class="pp" style="left:-194px" width="200" height="120" viewBox="-194 -100 200 120">'
                f'<polyline points="0,0 -100,-66 -150,-66"/><circle cx="0" cy="0" r="6"/></svg>'
                f'<div class="tag small" style="right:150px;top:-92px"><div class="row"><div class="edge"></div>'
                f'<span class="t">{p["text"]}</span></div>{sub}</div></div>')
    return (f'<div class="pin" id="{pid}"><svg class="pp" width="200" height="120" viewBox="-6 -100 200 120">'
            f'<polyline points="0,0 100,-66 150,-66"/><circle cx="0" cy="0" r="6"/></svg>'
            f'<div class="tag small" style="left:150px;top:-92px"><div class="row"><div class="edge"></div>'
            f'<span class="t">{p["text"]}</span></div>{sub}</div></div>')


# ---------- one overlay per kind (user, 2026-12-22: "keep the dates layer as different ... another layer for showing map
# routes another for showing places/name cards ... you can keep the pointers in this layer") ----------
# ACV_SPLIT=1 with any builder: build() writes, next to the usual page, one transparent page per kind the shot has, in
# <out_dir>_<kind>/ : dates (date, day count, clock), routes (lines, walkers, zones), places (pointers, names, cards),
# counter (a number that is not a date). Order in the edit, bottom to top: plate, routes, places, counter, dates.
KINDS = ("routes", "places", "counter", "dates")
KIND_OF = {"track_runtime": "*", "track_kick": "*", "pushed": "*",
           "day_tag": "dates", "dates": "dates", "clock": "dates", "day_line": "dates", "day_counter": "dates", "km_counter": "dates",
           "counter": "counter", "question": "places",
           "route": "routes", "troute": "routes", "zone": "routes", "tzone": "routes", "outline": "routes", "men": "routes",
           "headlight": "routes", "road_line": "routes", "straight": "routes",
           "card": "places", "ecard": "places", "vcard": "places", "place": "places", "label": "places", "side_label": "places",
           "tside_label": "places", "beacon": "places", "tbeacon": "places", "tlabel": "places", "tplace": "places", "pcard": "places",
           "pin3d": "places", "flag3d": "places"}
ONLY = None          # the kind being written now; None = everything
_seen = set()


def kind_of(lay):
    """which overlay a layer belongs to, from the function that made it. An unknown one stops the build: nothing is dropped unseen."""
    name = lay.__qualname__.split(".")[0]
    if name not in KIND_OF:
        raise KeyError(f"acv_cards.KIND_OF does not know the layer '{name}': add it")
    return KIND_OF[name]


def pick(lays):
    """the layers of the kind being written (a group such as `pushed` calls this on its own children)."""
    _seen.update(k for k in map(kind_of, lays) if k != "*") if ONLY is None and os.environ.get("ACV_SPLIT") else None
    return list(lays) if ONLY is None else [l for l in lays if kind_of(l) in ("*", ONLY)]


def build(scenes, tracks_dir, out_dir, cards_only=False, date=None, title="", **kw):
    """_build(), and with ACV_SPLIT=1 also one page per kind of overlay (see above)."""
    global ONLY
    split = cards_only and os.environ.get("ACV_SPLIT")
    _seen.clear()
    res = _build(scenes, tracks_dir, out_dir, cards_only=cards_only, date=date, title=title, **kw)
    if split:
        have = set(_seen)
        if any(sc["pins"] for sc in scenes): have.add("places")
        if date and any(sc.get("date") for sc in scenes): have.add("dates")
        try:
            for k in KINDS:
                if k in have:
                    ONLY = k
                    _build(scenes, tracks_dir, out_dir.rstrip("/\\") + "_" + k, cards_only=True, date=date, title=f"{title} - {k}", **kw)
        finally:
            ONLY = None
        print("  layers:", " ".join(k for k in KINDS if k in have))
    return res


def _build(scenes, tracks_dir, out_dir, cards_only=False, date=None, title="", fps=24, edge=70, extra_css="", dust=False, extra_defs=None):
    """Write <out_dir>/index.html (+ kit assets). date = (big date text, small line) for scenes with date=True.
    A scene may also carry "under", "over" and "top": lists of layers drawn under its cards, over them, and over
    the date block too (its dark backing would dim anything under it), each a function
    f(scene_id, t0, fps) -> (html, [gsap lines]) (acv_routes.py makes them: zones, dotted routes, version cards).
    extra_css is added after the Look V1 CSS (acv_routes.CSS for those layers).
    dust=False (user, 2026-12-19: "remove the grunge/noise overlays, just a bit of grain is more than enough. Make it
    look cinematic"): no dust specks or scratches, only the fine moving grain; dust=True brings the old look back."""
    _copy_kit(out_dir)
    css = open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read() + extra_css
    svgdefs = open(os.path.join(LOOK, "look_v1_defs.svg"), encoding="utf-8").read()
    if extra_defs is None and "url(#acvG" in css:   # the grainy glow filters theme "final" uses (acv_routes.GLOW_DEFS)
        import acv_routes
        extra_defs = acv_routes.GLOW_DEFS
    extra_defs = extra_defs or ""
    svgdefs += extra_defs
    html_scenes, js, videos = [], [], []
    t0 = 0.0
    for si, sc in enumerate(scenes):
        tr = json.load(open(os.path.join(tracks_dir, sc["shot"] + "_track.json")))
        n = tr["frames"]; dur = n / fps
        sid = f"s{si}"
        if not cards_only:
            videos.append(f'<video class="bg clip" id="{sid}v" src="assets/media/{sc["shot"]}_{sc.get("ver", "v1")}.mp4" muted playsinline '
                          f'data-start="{t0:.4f}" data-duration="{dur:.4f}" data-track-index="0"></video>')
        els = [] if cards_only else ['<div class="grade"></div><div class="vig"></div>']
        for lay in pick(sc.get("under", [])):   # map layers under the cards (acv_routes: zones, dotted routes)
            h, j = lay(sid, t0, fps); els.append(h); js.extend(j)
        for pi, p in enumerate(sc["pins"] if ONLY in (None, "places") else []):
            pid = f"{sid}p{pi}"
            els.append(_pin_html(pid, p, tr, n))
            pos = tr["pos"]
            ok = []
            for f in range(1, n + 1):   # visible: point not hidden, inside the frame away from the edges, inside its window
                x, y, v = pos[str(f)][p["a"]]
                ok.append(bool(v) and edge < x < 1920 - edge and edge < y < 1080 - edge and p["win"][0] <= f <= p["win"][1])
            js.append(f'tl.set("#{pid}", {{autoAlpha: 0}}, 0);')
            for f in range(1, n + 1):
                x, y, _ = pos[str(f)][p["a"]]
                ts = t0 if f == 1 else t0 + (f - 1.5) / fps   # half a frame early, never on the rounded frame time
                js.append(f'tl.set("#{pid}", {{x: {x}, y: {y}, force3D: true}}, {ts:.6f});')
            f = 0   # fade in/out on each visible run longer than half a second
            while f < n:
                if ok[f]:
                    g = f
                    while g + 1 < n and ok[g + 1]:
                        g += 1
                    if g - f > 12:
                        js.append(f'tl.to("#{pid}", {{autoAlpha: 1, duration: 0.45, ease: "power2.out"}}, {t0 + f / fps:.4f});')
                        if g < n - 1:
                            js.append(f'tl.to("#{pid}", {{autoAlpha: 0, duration: 0.3, ease: "power1.in"}}, {t0 + max(f, g - 7) / fps:.4f});')
                    f = g + 1
                else:
                    f += 1
        for lay in pick(sc.get("over", [])):    # layers over the cards (acv_routes: version cards, place labels, DAY n tag)
            h, j = lay(sid, t0, fps); els.append(h); js.extend(j)
        if sc.get("date") and date and ONLY in (None, "dates"):
            els.append(f'<div class="dateback"></div><div class="neon">{date[0]}</div>'
                       f'<div class="tag small days"><div class="row"><div class="edge"></div><span class="t">{date[1]}</span></div></div>')
        for lay in pick(sc.get("top", [])):     # layers above the date block too (acv_routes.day_tag: under the days box)
            h, j = lay(sid, t0, fps); els.append(h); js.extend(j)
        if not cards_only:
            els.append((f'<div class="dust" id="{sid}d"></div>' if dust else '') + f'<div class="grain" id="{sid}g"></div>')
        html_scenes.append(f'<div id="{sid}" class="scene clip" data-start="{t0:.4f}" data-duration="{dur:.4f}" data-track-index="1">\n  '
                           + "\n  ".join(els) + "\n</div>")
        if not cards_only:   # film dust and grain move every 2 frames (seeded, so every render is the same)
            dj = (f'tl.set("#{sid}d", {{backgroundPosition: Math.floor(r*900)+"px "+Math.floor(rnd()*700)+"px", opacity: .32 + rnd()*.16}}, {t0:.4f} + f/{fps}); ') if dust else ''
            js.append(f'for (let f = 0; f < {n}; f += 2) {{ const r = rnd(); ' + dj +
                      f'tl.set("#{sid}g", {{backgroundPosition: Math.floor(rnd()*512)+"px "+Math.floor(rnd()*512)+"px"}}, {t0:.4f} + f/{fps}); }}')
        t0 += dur
    total = t0
    seeds = re.findall(r'<feTurbulence id="([\w-]+)"', extra_defs)
    if seeds:   # the glow's grain moves every 2 frames like the film grain (seeded, so every render is the same)
        sel = ",".join("#" + i for i in seeds)
        js.append(f'for (let f = 0; f < {int(round(total * fps))}; f += 2) tl.set("{sel}", {{attr: {{seed: 1 + Math.floor(rnd()*9973)}}}}, f/{fps});')
    if not dust:   # cinematic finish: a slightly softer vignette (the grain stays at 12 %)
        css += ".vig { background: radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,.48) 100%); }\n"
    if cards_only:
        css += "html, body, #root { background: transparent !important; }\n"   # the look paints #root black too
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<!-- {title} -->
<style>{css}</style>
</head>
<body>
{svgdefs}
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{total:.4f}" data-layout-allow-overlap>
{chr(10).join(videos)}
{chr(10).join(html_scenes)}
</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script>
  window.__timelines = window.__timelines || {{}};
  let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + j for j in js)}
  tl.set({{}}, {{}}, {total:.4f});
  window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(html)
    return os.path.join(out_dir, "index.html"), total
