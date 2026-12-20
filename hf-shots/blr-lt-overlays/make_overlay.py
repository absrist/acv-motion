"""Living Terrain overlays for the Bengaluru city moves (2026-12-19).
One HyperFrames project per shot: the Blender plate (lpcity/out or from_mac/<shot>_plate_v1.mp4) with
 - labels that follow the camera (from <shot>_track.json, chapter-card pin style),
 - optionally the year + built-share counter (years from the track, share from the IISc curve the film quotes),
 - light grain and the cards' soft vignette.
Usage: python -I make_overlay.py <shot> [<shot> ...]   then render each project (see render line printed).
Spec per shot: OVL below (labels to show, counter on/off, extra kicker text).
"""
import time, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.normpath(os.path.join(HERE, "..", "..", "blender", "bengaluru", "stages"))
SHOTS = json.load(open(os.path.join(ST, "lpshots.json"), encoding="utf-8"))
SHOTS.update(json.load(open(os.path.join(ST, "plinths.json"), encoding="utf-8")))   # data plinths (build_plinth.py)
FONTS = os.path.join(HERE, "..", "blr-lp-titlecards", "assets", "fonts")
# IISc / Ramachandra et al. 2023 (Table 5): built-up share of the city
VER = os.environ.get("LT_VER", "v4")    # city plates: v4 = v3 + ChatGPT city kit (2026-12-19); v3 = whites with subtle light greys, window rows, real high-rises
PVER = os.environ.get("LT_PVER", "v2")  # data-plinth plates
OUTV = os.environ.get("LT_OUT", "v3")   # finished shots in the film folder: _LT_v3 = v4 plates (city kit), _LT_v2 = v3 plates
PLN = set(json.load(open(os.path.join(ST, "plinths.json"), encoding="utf-8")))
CURVE = [(1973, 8.05), (1999, 35.51), (2005, 48.52), (2014, 69.42), (2022, 86.63)]
OVL = {
    "CH00_S02_1973_city": {"labels": ["Cubbon Park", "Lalbagh", "Hebbal Lake", "Bellandur Lake"], "counter": "year"},
    "CH00_S03_city_fills": {"labels": ["Bellandur Lake", "Hebbal Lake"], "counter": "both"},
    "CH00_S07_lake_pullback": {"labels": ["Ulsoor Lake"]},
    "CH01_S09_1973_pullback": {"labels": ["Bellandur Lake", "Ulsoor Lake", "Lalbagh"], "counter": "year"},
    "CH02_S02_institutions": {"labels": ["IISc", "HAL", "BEL", "ISRO"], "counter": "year", "stagger": 2.2},
    "CH02_S07_outward": {"labels": [], "counter": "year"},
    "CH03_S03_city_fills_se": {"labels": ["Bellandur Lake", "Ulsoor Lake", "Lalbagh"], "counter": "both"},
    "CH03_S06_edge_north": {"labels": ["Yelahanka"], "counter": "year"},
    "CH03_S06_edge_east": {"labels": ["Whitefield"], "counter": "year"},
    "CH03_S06_edge_west": {"labels": ["Kengeri"], "counter": "year"},
    "CH03_S10_east_towers": {"labels": [], "lines": [
        {"from": "water_src", "to": "water_end", "col": "#2F8FD0", "t": 7.0, "label": "WATER IN"},
        {"from": "road_src", "to": "road_end", "col": "#4A4741", "t": 10.0, "label": "ROAD OUT"},
        {"from": "drain_src", "to": "drain_end", "col": "#2F8FD0", "t": 13.0, "label": "DRAIN"}],
        "dash_at": 16.0, "lines_out": 19.2,
        "caption": {"t": 27.6, "text": "Every new tower needs all three.<br>The towers came first."}},
    "CH04_S02_orr": {"labels": ["Silk Board", "Marathahalli", "Bellandur Lake"]},
    "CH04_S05_orr_corridor": {"labels": ["Silk Board", "K.R. Puram"]},
    "CH05_S02_lockdown": {"labels": ["Bellandur Lake"]},
    "CH05_S05_traffic_returns": {"labels": ["Bellandur Lake"]},
    "CH08_S05_lake_push": {"labels": ["Ulsoor Lake"]},
    # city line shots (2026-12-20, on the real map; lines from OSM, checked against Google Maps)
    "CH04_S08_metro_lines": {"labels": [], "captions": [
        {"t": 2.2, "out": 8.6, "text": "PURPLE"}, {"t": 7.4, "out": 12.6, "text": "GREEN"}, {"t": 12.6, "out": 16.8, "text": "YELLOW"},
        {"t": 16.8, "out": 21.4, "text": "PINK"}, {"t": 22.6, "text": "OVER 100 KM OPEN · 2026"}]},
    "CH06_S02_boundaries": {"labels": ["Old city", "Cantonment"], "stagger": 0.8, "captions": [
        {"t": 1.5, "out": 7.5, "text": "1949 · ONE CORPORATION"}, {"t": 8.5, "out": 13.6, "text": "1976 · A PLANNING BODY"},
        {"t": 14.2, "out": 23.0, "text": "2007 · THE CITY, TRIPLED"}, {"t": 23.6, "text": "SEPTEMBER 2025 · FIVE CORPORATIONS"}]},
    "CH07_S04_floods": {"labels": [], "captions": [{"t": 2.5, "out": 13.0, "text": "THE OLD CHANNELS"}, {"t": 14.5, "text": "SEPTEMBER 2022"}]},
    "CH08_S03_census_line": {"labels": [], "captions": [{"t": 4.0, "text": "1 MARCH 2027 · THE COUNT"}]},
    "CH06_S03_six_bodies": {"labels": [], "captions": [
        {"t": 0.6, "out": 5.2, "text": "THE CORPORATIONS"}, {"t": 5.6, "out": 9.5, "text": "LAND"}, {"t": 9.7, "out": 13.7, "text": "WATER"},
        {"t": 13.9, "out": 17.4, "text": "BUSES"}, {"t": 17.5, "out": 19.5, "text": "METRO"}, {"t": 19.7, "out": 24.0, "text": "POWER"},
        {"t": 25.0, "text": "SIX BODIES · SAME STREETS"}]},
    # data plinths: numbers as the narration says them (VO script v6)
    "CH04_S03_vehicles_double": {"style": "gpt", "compare": True, "counter": "value", "kick": "REGISTERED VEHICLES", "fmt": "lakh", "sub_year_until": 840,
        "from_track": {"key": "fill", "in": [0.4375, 1.0], "out": [56, 128]}, "subs": [[1, "2015"]],
        "labels": ["Silk Board"], "labels_from": 1.0, "stagger": 0.6, "yr_px": 92},
    "CH03_S05_lakes_207_93": {"style": "gpt", "compare": True, "counter": "value", "kick": "WATER BODIES", "fmt": "{v}", "from_frac": [207, 93], "sub_year_until": 300,
                              "subs": [[1, "1973"], [322, "thirty-odd years later"], [470, "A later survey of 105 lakes: building or dumping in almost all"]],
                              "labels": ["Bellandur Lake", "Varthur Lake", "Madiwala Lake"], "labels_from": 21.0, "stagger": 0.6},
    "CH02_S06_population_18x": {"labels": ["1951", "today"], "counter": "value", "kick": "PEOPLE", "fmt": "{v}x", "show_from": 150,
                                "text": {"1951": "1951 · UNDER 8 LAKH", "today": "TODAY · ABOUT 1.5 CRORE"}},
    "CH08_S02_two_answers": {"labels": ["90 days", "7 months"], "stagger": 1.2,
                             "text": {"90 days": "ABOUT 90 DAYS · AN ASSEMBLY MEMBER", "7 months": "ABOUT 7 MONTHS · THE WATER BOARD"}},
}


def share(y):
    if y <= CURVE[0][0]: return CURVE[0][1]
    for (y0, s0), (y1, s1) in zip(CURVE, CURVE[1:]):
        if y <= y1: return s0 + (s1 - s0) * (y - y0) / (y1 - y0)
    return CURVE[-1][1]


def plate_path(shot):
    # newest complete plate of the allowed versions (LT_VERS, e.g. "v5,v4": the Mac's glow re-renders win over v4), PC or Mac
    vs = [PVER] if shot in PLN else [v.strip() for v in os.environ.get("LT_VERS", "v5,%s" % VER).split(",") if v.strip()]
    best = None
    for v in vs:
        for d in ("out", "from_mac"):
            p = os.path.join(ST, "lpcity", d, shot + "_plate_%s.mp4" % v); t = os.path.join(ST, "lpcity", d, shot + "_track_%s.json" % v)
            if os.path.exists(p) and os.path.exists(t):      # the track is copied after the plate is complete
                if best is None or vs.index(v) < vs.index(best[2]) or (v == best[2] and os.path.getmtime(p) > os.path.getmtime(best[0])): best = (p, t, v)
    return (best[0], best[1]) if best else (None, None)


def build(shot):
    S, O = SHOTS[shot], OVL.get(shot, {})
    plate, trkp = plate_path(shot)
    if not plate: print("no plate yet for", shot); return None
    T = json.load(open(trkp)); NF, FPS = T["frames"], T["fps"]; dur = NF / FPS
    P = os.path.join(HERE, shot); os.makedirs(os.path.join(P, "assets", "media"), exist_ok=True)
    shutil.copytree(FONTS, os.path.join(P, "assets", "fonts"), dirs_exist_ok=True)
    shutil.copy2(plate, os.path.join(P, "assets", "media", "plate.mp4"))
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "paths": {"assets": "assets"}},
              open(os.path.join(P, "hyperframes.json"), "w"), indent=1)
    json.dump({"id": "blr-lt-" + shot.lower(), "name": shot + " Living Terrain overlay"}, open(os.path.join(P, "meta.json"), "w"))
    pins, js = [], []
    labs = [l for l in O.get("labels", []) if l in T["labels"]]
    # where each pin sits most of the time (median of its visible frames): decides label side and stem height
    med = {}
    for lab in labs:
        v = sorted((x, y) for x, y, ok in T["labels"][lab] if ok and 0 <= x <= 1920 and 0 <= y <= 1080)
        med[lab] = (v[len(v) // 2][0], sorted(q[1] for q in v)[len(v) // 2]) if v else (-1, -1)
    stem = {lab: 70 for lab in labs}
    for a in labs:
        for b in labs:
            if a < b and abs(med[a][0] - med[b][0]) < 300 and abs(med[a][1] - med[b][1]) < 80:
                far = a if med[a][1] < med[b][1] else b
                stem[far] = 140
    G = O.get("style") == "gpt"          # ChatGPT's number and label style (2026-12-19): ivory numbers on a soft dark corner, chip labels
    for i, lab in enumerate(labs):
        tr = T["labels"][lab]; pid = "p%d" % i
        side = " r" if med[lab][0] > 1480 else (" l" if 0 <= med[lab][0] < 440 else "")
        L = stem[lab]
        pins.append('<div class="pin%s%s" id="%s"><div class="stem" style="top:-%dpx;height:%dpx"></div>%s<div class="dot"></div><div class="lab" style="top:-%dpx">%s</div></div>'
                    % (side, " g" if G else "", pid, L + 8, L, ('<div class="ring" id="%sr"></div>' % pid) if G else "", L + 42 + (6 if G else 0),
                       O.get("text", {}).get(lab, lab.upper())))
        t_in = O.get("labels_from", 0.8) + i * O.get("stagger", 0.35)
        js.append('tl.fromTo("#%s",{opacity:0},{opacity:1,duration:0.7,ease:"power1.out"},%.3f);' % (pid, t_in))
        if G:                            # a thin ring leaves the dot slowly and fades, then the next (one every 2.8 s, gone by 44 px)
            tq = t_in + 0.4
            while tq < dur - 0.3:
                js.append('tl.set("#%sr",{scale:1,opacity:0.9},%.3f);tl.to("#%sr",{scale:3.15,opacity:0,duration:2.8,ease:"sine.out"},%.3f);' % (pid, tq, pid, tq))
                tq += 2.8
        last = None
        for f, (x, y, vis) in enumerate(tr, start=1):
            if not vis or not (96 < x < 1824 and 150 < y < 1026): x, y = -999, -999       # inside the action-safe box only
            xy = (round(x, 1), round(y, 1))
            if xy == last: continue
            last = xy
            js.append('tl.set("#%s",{x:%s,y:%s,force3D:true},%.6f);' % (pid, xy[0], xy[1], max(0.0, (f - 1.5) / FPS)))
    # lines that reach out to a point and stop short (3.10), drawn on in turn, then dashed with a question mark
    svg = []
    for i, Ln in enumerate(O.get("lines", [])):
        A, Bp = T["labels"][Ln["from"]], T["labels"][Ln["to"]]; lid = "ln%d" % i; t0 = Ln["t"]; du = Ln.get("dur", 1.6)
        # neon glow under every drawn line (user, 2026-12-20: "metro lines, or any routes ... need some glow, like a neon glow")
        svg.append('<line id="%sw" stroke="%s" stroke-width="18" stroke-opacity="0.8" filter="url(#neon)" stroke-linecap="round" x1="0" y1="0" x2="0" y2="0"/>'
                   '<line id="%s" stroke="%s" stroke-width="5" stroke-linecap="round" x1="0" y1="0" x2="0" y2="0"/>' % (lid, Ln["col"], lid, Ln["col"]))
        pins.append('<div class="llab" id="%sl">%s</div><div class="qm" id="%sq">?</div>' % (lid, Ln["label"], lid))
        for f in range(1, NF + 1):
            t = (f - 1) / FPS
            if t < t0 - 0.1 or t > O.get("lines_out", 1e9) + 0.8: continue
            q = min(1.0, max(0.0, (t - t0) / du)); q = q * q * (3 - 2 * q)
            (ax_, ay_, _), (bx_, by_, _) = A[f - 1], Bp[f - 1]
            ex, ey = ax_ + (bx_ - ax_) * q, ay_ + (by_ - ay_) * q
            ts = max(0.0, (f - 1.5) / FPS); at = '{attr:{x1:%.1f,y1:%.1f,x2:%.1f,y2:%.1f}}' % (ax_, ay_, ex, ey)
            js.append('tl.set("#%s",%s,%.6f);tl.set("#%sw",%s,%.6f);' % (lid, at, ts, lid, at, ts))
            js.append('tl.set("#%sl",{x:%.1f,y:%.1f},%.6f);tl.set("#%sq",{x:%.1f,y:%.1f},%.6f);' % (lid, ax_ + (bx_ - ax_) * 0.72, ay_ + (by_ - ay_) * 0.72, ts, lid, bx_, by_, ts))
        js.append('tl.fromTo("#%sl",{opacity:0},{opacity:1,duration:0.5},%.3f);' % (lid, t0 + 0.4))
        if "dash_at" in O:
            js.append('tl.set(["#%s","#%sw"],{attr:{"stroke-dasharray":"12 14"}},%.3f);tl.fromTo("#%sq",{opacity:0,scale:0.6},{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"},%.3f);'
                      % (lid, lid, O["dash_at"] + i * 0.25, lid, O["dash_at"] + i * 0.25))
        if "lines_out" in O:
            js.append('tl.to(["#%s","#%sw","#%sl","#%sq"],{opacity:0,duration:0.7},%.3f);' % (lid, lid, lid, lid, O["lines_out"]))
    if svg:
        pins.insert(0, '<svg id="lines" width="1920" height="1080" viewBox="0 0 1920 1080"><defs><filter id="neon" x="-20%%" y="-20%%" width="140%%" height="140%%">'
                       '<feGaussianBlur stdDeviation="7"/></filter></defs>%s</svg>' % "".join(svg))
    if "caption" in O:
        pins.append('<div id="cap"><span class="card">%s</span></div>' % O["caption"]["text"])
        js.append('tl.fromTo("#cap",{opacity:0,y:12},{opacity:1,y:0,duration:1.1,ease:"power2.out"},%.3f);' % O["caption"]["t"])
    # timed captions (2026-12-20): [{"t": in, "out": out or None, "text": ...}], one at a time, same place and look as "caption"
    for ci_, C in enumerate(O.get("captions", [])):
        pins.append('<div class="capn" id="cap%d"><span class="card">%s</span></div>' % (ci_, C["text"]))
        js.append('tl.fromTo("#cap%d",{opacity:0,y:12},{opacity:1,y:0,duration:0.9,ease:"power2.out"},%.3f);' % (ci_, C["t"]))
        if C.get("out"):
            js.append('tl.to("#cap%d",{opacity:0,y:-8,duration:0.6,ease:"power2.in"},%.3f);' % (ci_, C["out"]))
    def fmtv(O_, v):
        if O_["fmt"] == "lakh":
            c_, l_ = divmod(int(round(v)), 100)
            return ("%d crore %d lakh" % (c_, l_)) if c_ and l_ else ("%d crore" % c_ if c_ else "%d lakh" % l_)
        return O_["fmt"].format(v=int(v))
    cnt = ""
    mode = O.get("counter")
    if mode == "value":     # a number from the plinth track (tiles left, blocks so far), plus optional lines that change
        vals = T.get("value") or [0] * NF; f0 = O.get("show_from", 1)
        if "from_frac" in O and T.get("lost_frac"):      # a count in step with the water that goes on the map (3.5)
            a_, b_ = O["from_frac"]; vals = [a_ - (a_ - b_) * q for q in T["lost_frac"]]
        if "from_track" in O and T.get(O["from_track"]["key"]):   # a count in step with something on the map (4.3: the queues)
            ft = O["from_track"]; (i0, i1), (o0, o1) = ft["in"], ft["out"]
            vals = [o0 + (o1 - o0) * min(1.0, max(0.0, (q - i0) / (i1 - i0))) for q in T[ft["key"]]]
        sub0 = O.get("subs", [[1, ""]])[0][1]
        if G:
            # ChatGPT's layout: terracotta kicker, ivory rule, ivory number, year chip; the first value stays below as the smaller comparison
            cnt = ('<div id="cnt" class="g"><div class="kick">%s</div><div class="rule"></div><div class="yr" id="yr"%s>%s</div>'
                   '<div><span class="chip" id="sb">%s</span></div>'
                   '<div id="cmp"><div class="cv"><div class="v">%s</div><span class="chip">%s</span></div><div class="bar"></div></div>'
                   '<div class="pc" id="pc2"></div></div>'
                   % (O.get("kick", ""), (' style="font-size:%dpx"' % O["yr_px"]) if O.get("yr_px") else "", fmtv(O, vals[f0 - 1]), sub0,
                      fmtv(O, vals[f0 - 1]), sub0))
            pins.insert(0, '<div id="corner"></div>')
            js.append('tl.fromTo("#corner",{opacity:0},{opacity:1,duration:1.2,ease:"power1.out"},%.3f);' % max(0.2, (f0 - 1) / FPS - 0.5))
            if O.get("compare"):
                v0 = fmtv(O, vals[f0 - 1]); fc = next((f for f, v in enumerate(vals, start=1) if f >= f0 and fmtv(O, v) != v0), None)
                if fc: js.append('tl.fromTo("#cmp",{opacity:0,y:-8},{opacity:1,y:0,duration:0.8,ease:"power2.out"},%.3f);' % max(0.0, (fc - 1) / FPS - 0.2))
        else:
            cnt = ('<div id="cnt"><div class="kick">%s</div><div class="rule"></div><div class="yr" id="yr"%s>%s</div><div class="pc" id="sb">%s</div></div>'
                   % (O.get("kick", ""), (' style="font-size:%dpx"' % O["yr_px"]) if O.get("yr_px") else "", fmtv(O, vals[f0 - 1]), sub0))
        js.append('tl.fromTo("#cnt",{opacity:0,y:10},{opacity:1,y:0,duration:0.9,ease:"power2.out"},%.3f);' % max(0.4, (f0 - 1) / FPS - 0.3))
        lv = int(round(vals[f0 - 1])) if O["fmt"] == "lakh" else int(vals[f0 - 1])
        for f, v in enumerate(vals, start=1):
            if f < f0: continue
            if (int(round(v)) if O["fmt"] == "lakh" else int(v)) != lv:
                js.append('tl.set("#yr",{textContent:"%s"},%.6f);' % (fmtv(O, v), max(0.0, (f - 1.5) / FPS))); lv = int(round(v)) if O["fmt"] == "lakh" else int(v)
        if O.get("sub_year_until"):                       # the line under the number runs with the year until then
            ly_ = None
            for f, yv in enumerate(T.get("year") or [], start=1):
                if f > O["sub_year_until"]: break
                if int(yv + 1e-6) != ly_:
                    ly_ = int(yv + 1e-6); js.append('tl.set("#sb",{textContent:"%d"},%.6f);' % (ly_, max(0.0, (f - 1.5) / FPS)))
        for f, txt in O.get("subs", [])[1:]:
            tgt = "#pc2" if (G and len(txt) > 26) else "#sb"      # gpt style: short words in the chip, a sentence on its own line
            js.append('tl.to("%s",{opacity:0,duration:0.3},%.3f);tl.set("%s",{textContent:"%s"},%.3f);tl.to("%s",{opacity:1,duration:0.5},%.3f);'
                      % (tgt, (f - 1) / FPS - 0.3, tgt, txt, (f - 1) / FPS, tgt, (f - 1) / FPS + 0.02))
        mode = None
    if mode:
        yrs = T.get("year") or [2026] * NF
        cnt = ('<div id="cnt"><div class="kick">%s</div><div class="rule"></div><div class="yr" id="yr">%d</div>%s</div>'
               % ("BENGALURU" if mode == "year" else "BUILT OVER", int(yrs[0]),
                  '<div class="pc"><span id="pc">%d</span>%% of the land</div>' % round(share(int(yrs[0]))) if mode == "both" else ""))
        js.append('tl.fromTo("#cnt",{opacity:0,y:10},{opacity:1,y:0,duration:0.9,ease:"power2.out"},0.4);')
        ly, lp = int(yrs[0]), round(share(int(yrs[0])))
        for f, yv in enumerate(yrs, start=1):
            y_i = int(yv + 1e-6); p_i = round(share(y_i))
            t = max(0.0, (f - 1.5) / FPS)
            if y_i != ly: js.append('tl.set("#yr",{textContent:"%d"},%.6f);' % (y_i, t)); ly = y_i
            if mode == "both" and p_i != lp: js.append('tl.set("#pc",{textContent:"%d"},%.6f);' % (p_i, t)); lp = p_i
    html = TEMPLATE.replace("{DUR}", "%.4f" % dur).replace("{PINS}", "\n      ".join(pins)).replace("{CNT}", cnt).replace("{JS}", "\n      ".join(js)).replace("{SHOT}", shot)
    open(os.path.join(P, "index.html"), "w", encoding="utf-8").write(html)
    print("built", P, "%.2f s" % dur, len(labs), "labels", "counter" if mode else "")
    return P


TEMPLATE = """<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, initial-scale=1.0" />
    <title>{SHOT} Living Terrain</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Fraunces"; src: url("assets/fonts/Fraunces-latin-var.woff2") format("woff2"); font-weight: 100 900; }
      @font-face { font-family: "IBM Plex Sans"; src: url("assets/fonts/IBMPlexSans-latin-var.woff2") format("woff2"); font-weight: 100 700; }
      html, body { margin: 0; padding: 0; width: 1920px; height: 1080px; overflow: hidden; background: #C7DCE4; }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
      #plate { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }
      .pin { position: absolute; left: 0; top: 0; width: 0; height: 0; will-change: transform; }
      .pin .dot { position: absolute; left: -6px; top: -6px; width: 12px; height: 12px; border-radius: 6px; background: #C8613A; box-shadow: 0 0 0 3px rgba(248,247,241,0.85); }
      .pin .stem { position: absolute; left: -0.75px; top: -78px; width: 1.5px; height: 70px; background: rgba(40,43,41,0.6); }
      /* every map name sits in a box card (user, 2026-12-20: "For all the maps titles, use a box card, so that the name is visible clearly") */
      .pin .lab { position: absolute; left: 0; top: -112px; transform: translateX(-50%); white-space: nowrap; font-family: "IBM Plex Mono", monospace; font-weight: 500; font-size: 22px; letter-spacing: 0.3em; color: #2A2E2C;
        background: rgba(246,243,236,0.96); padding: 7px 10px 5px 17px; border-radius: 4px; box-shadow: 0 1px 2px rgba(20,24,22,0.25), 0 3px 12px rgba(20,24,22,0.18); border-left: 3px solid #C8613A; }
      .pin.r .lab { transform: translateX(-100%); margin-left: 10px; }
      .pin.l .lab { transform: none; margin-left: -10px; }
      #lines { position: absolute; left: 0; top: 0; }
      .llab, .qm { position: absolute; left: 0; top: 0; will-change: transform; white-space: nowrap; text-shadow: 0 0 6px rgba(255,255,255,0.95), 0 0 2px rgba(255,255,255,0.95); }
      .llab { font-family: "IBM Plex Mono", monospace; font-weight: 500; font-size: 24px; letter-spacing: 0.3em; color: #2A2E2C; margin: -50px 0 0 -40px; text-shadow: none;
        background: rgba(246,243,236,0.96); padding: 7px 10px 5px 17px; border-radius: 4px; box-shadow: 0 1px 2px rgba(20,24,22,0.25), 0 3px 12px rgba(20,24,22,0.18); }
      .qm { font-family: "Fraunces", serif; font-weight: 700; font-size: 60px; color: #8E3A22; margin: -62px 0 0 14px; }
      #cap { position: absolute; left: 360px; top: 790px; width: 1200px; padding: 30px 0 34px; text-align: center; font-family: "Fraunces", serif; font-weight: 700; font-size: 54px; line-height: 1.18; color: #212423; }
      .capn { position: absolute; left: 360px; top: 880px; width: 1200px; padding: 26px 0 30px; opacity: 0; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 40px; letter-spacing: 0.14em; color: #212423; }
      #cap .card, .capn .card { display: inline-block; background: rgba(246,243,236,0.96); padding: 16px 34px 14px; border-radius: 5px; box-shadow: 0 1px 3px rgba(20,24,22,0.25), 0 6px 22px rgba(20,24,22,0.20); }
      .capn .card { padding: 14px 30px 12px 34px; }
      #cnt { position: absolute; right: 150px; top: 150px; text-align: right; text-shadow: 0 0 14px rgba(255,255,255,0.85), 0 0 3px rgba(255,255,255,0.9); }
      #cnt .kick { font-family: "IBM Plex Mono", monospace; font-weight: 500; font-size: 24px; letter-spacing: 0.42em; margin-right: -0.42em; color: #8E3A22; }
      #cnt .rule { width: 260px; height: 1.5px; background: rgba(40,43,41,0.55); margin: 18px 0 16px auto; }
      #cnt .yr { font-family: "Fraunces", serif; font-weight: 700; font-size: 112px; line-height: 1; color: #212423; font-variant-numeric: tabular-nums; }
      #cnt .pc { font-family: "IBM Plex Sans", sans-serif; font-weight: 500; font-size: 30px; color: #3C403D; margin-top: 14px; font-variant-numeric: tabular-nums; }
      #corner { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; opacity: 0;
        background: radial-gradient(ellipse 1420px 830px at 100% 0%, rgba(30,35,33,0.82) 0%, rgba(30,35,33,0.64) 34%, rgba(30,35,33,0.30) 60%, rgba(30,35,33,0) 82%); }
      #cnt.g { right: 120px; top: 105px; text-shadow: 0 1px 16px rgba(16,20,18,0.30); }
      #cnt.g .kick { color: #E0916C; font-weight: 600; }
      #cnt.g .rule { width: 470px; background: rgba(236,230,218,0.75); margin: 16px 0 18px auto; }
      #cnt.g .yr { color: #ECE6DA; font-size: 92px; }
      #cnt.g .chip { display: inline-block; margin-top: 16px; padding: 5px 12px 3px; border-radius: 4px; background: rgba(236,230,218,0.9); color: #2A2E2C; text-shadow: none;
        font-family: "IBM Plex Mono", monospace; font-weight: 500; font-size: 26px; letter-spacing: 0.06em; line-height: 1.2; font-variant-numeric: tabular-nums; }
      #cnt.g #cmp { display: flex; justify-content: flex-end; gap: 18px; margin-top: 34px; opacity: 0; }
      #cnt.g #cmp .v { font-family: "Fraunces", serif; font-weight: 700; font-size: 46px; line-height: 1; color: rgba(236,230,218,0.92); font-variant-numeric: tabular-nums; }
      #cnt.g #cmp .chip { font-size: 22px; margin-top: 10px; background: rgba(236,230,218,0.78); }
      #cnt.g #cmp .bar { width: 3px; background: #C96B4B; border-radius: 1px; }
      #cnt.g .pc { color: #DCD6CA; font-size: 28px; max-width: 600px; margin: 22px 0 0 auto; line-height: 1.3; opacity: 0; }
      .pin.g .lab { border-left: none; padding: 7px 10px 5px 16px; }
      .pin.g .stem { background: rgba(42,46,44,0.78); }
      .pin.g .dot { left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 7px; background: #C96B4B; box-shadow: 0 0 0 2.5px #F6F3EC; }
      .pin.g .ring { position: absolute; left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 50%; border: 1.5px solid #C96B4B; box-sizing: border-box; opacity: 0; }
      .grade { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 64%, rgba(25,30,34,0.20) 100%); }
      #grain { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; overflow: hidden; pointer-events: none; }
      #grain-tex { position: absolute; left: -256px; top: -256px; width: 2432px; height: 1592px; opacity: 0.07; mix-blend-mode: multiply;
        background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='256' height='256'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='256' height='256' filter='url(%23g)'/%3E%3C/svg%3E"); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
      <video id="plate" class="clip" src="assets/media/plate.mp4" muted playsinline data-start="0" data-duration="{DUR}" data-track-index="0"></video>
      <div id="ovl" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-allow-overflow>
      {PINS}
      {CNT}
      </div>
      <div class="grade clip" id="vig" data-start="0" data-duration="{DUR}" data-track-index="2"></div>
      <div id="grain" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3"><div id="grain-tex"></div></div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      {JS}
      for (let i = 0; i * 0.0833 < {DUR}; i++) tl.set("#grain-tex", { x: ((i * 73) % 256) - 128, y: ((i * 151) % 256) - 128 }, i * 0.0833);
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

FILMOUT = r"S:\ACViO\Bengaluru - The City Running Out Of Room\05 Videos\Graphics\Living Terrain v1"


def render(shot, p):
    """render the overlay project and copy it into the film folder (skips shots already there)"""
    import subprocess
    dst = os.path.join(FILMOUT, shot + "_LT_%s.mp4" % OUTV)
    if os.path.exists(dst):
        pp_ = plate_path(shot)[0]
        if not (pp_ and os.path.getmtime(pp_) > os.path.getmtime(dst) + 60): print("already in the film folder:", dst); return
        # a newer plate (re-render, e.g. the 2026-12-20 lake fix): keep the old film shot in _Old versions, then remake
        od_ = os.path.join(FILMOUT, "_Old versions"); os.makedirs(od_, exist_ok=True)
        shutil.move(dst, os.path.join(od_, shot + "_LT_%s_before_%s.mp4" % (OUTV, time.strftime("%Y%m%d_%H%M", time.localtime(os.path.getmtime(dst))))))
        print("older film shot moved to _Old versions:", shot, flush=True)
    env = dict(os.environ, HYPERFRAMES_TELEMETRY_DISABLED="1")
    cli = os.path.join(os.path.expanduser("~"), ".claude", "skills", "hyperframes", "scripts", "plugin-cli.mjs")
    out = os.path.join("renders", shot + "_LT_%s.mp4" % OUTV)
    r = subprocess.run(["node", cli, "render", "-o", out, "--fps", "24", "--crf", "14", "--browser-gpu", "--workers", "1"], cwd=p, env=env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if r.returncode == 0 and os.path.exists(os.path.join(p, out)):
        os.makedirs(FILMOUT, exist_ok=True); shutil.copy2(os.path.join(p, out), dst); print("rendered", dst, flush=True)
        od_ = os.path.join(FILMOUT, "_Old versions"); os.makedirs(od_, exist_ok=True)   # keep only the newest version in the film folder (user, 2026-12-20)
        for f_ in os.listdir(FILMOUT):
            m_ = re.match(re.escape(shot) + r"_LT_v(\d+)\.mp4$", f_)
            if m_ and f_ != os.path.basename(dst) and not os.path.exists(os.path.join(od_, f_)): shutil.move(os.path.join(FILMOUT, f_), os.path.join(od_, f_)); print("  older version moved to _Old versions:", f_, flush=True)
    else:
        print("RENDER FAILED", shot, flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--all" in sys.argv: args = [k for k in SHOTS if not k.startswith("_")]
    for s in args:
        fo_ = os.path.join(FILMOUT, s + "_LT_%s.mp4" % OUTV)
        if "--render" in sys.argv and os.path.exists(fo_):
            pp_ = plate_path(s)          # remake the film shot when its plate is newer (a re-render, e.g. the lake fix 2026-12-20)
            pp_ = pp_[0] if isinstance(pp_, tuple) else pp_
            if not (pp_ and os.path.exists(pp_) and os.path.getmtime(pp_) > os.path.getmtime(fo_) + 60): continue
        p = build(s)
        if p and "--render" in sys.argv: render(s, p)
        elif p:
            print(('  render: cd "%s"; node C:\\Users\\ACV\\.claude\\skills\\hyperframes\\scripts\\plugin-cli.mjs render -o renders\\%s_LT_' + OUTV + '.mp4 --fps 24 --crf 14 --browser-gpu --workers 1') % (p, s))
