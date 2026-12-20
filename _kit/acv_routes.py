"""ACVIO kit: the map grammar drawn over a Blender plate in the Look V1 style (made for Veerappan CH10, 2026-12-18).

Routes that draw on as a softly lit line whose glow lights the ground (a route nobody recorded; the dotted first
look is style="dots"), a fading start where the direction is unknown, grey routes for a version no eyewitness
report backs, hatched zones (forests named in reports, no spot made public),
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

Points are [x, y, visible] in 1920x1080 pixels; a hidden point (behind a hill) breaks the line. route(), zone(),
place() and the rest are for held frames (a still or a locked-off shot); troute(), tzone(), tbeacon() and
tside_label() take per-frame points from blender/veerappan/kidnap/render_plate.py "track" mode for a moving camera.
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


def _out(sel, out, t0):
    """GSAP line that takes a layer out (opacity 0) or steps it back (a lower opacity) at out = (time, opacity)."""
    if not out:
        return []
    t, o = (out, 0.0) if isinstance(out, (int, float)) else out
    return [f'tl.to("{sel}", {{opacity: {o}, duration: 0.5, ease: "power1.inOut"}}, {t0 + t:.4f});']


def _smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------- the lit route line (user, 2026-12-19: "instead of dotted routing showing the kidnap route, use a
# line, a bit lit, its glow lights the ground as well, not too much again very subtle") ----------------
# A thin bright core with a small halo, over a wide blurred glow in the accent colour blended with `screen`, so the
# ground under the line looks lit. Drawn from the timeline time in HyperFrames' hf-seek listener (still and moving
# shots alike): the line draws on, fades in where the start is unknown, breaks where a hill hides it.
CSS += """
.rline path { fill: none; stroke: #ff7a66; stroke-width: 2.4; stroke-linecap: butt; stroke-linejoin: round; }
.rline { filter: drop-shadow(0 0 2px rgba(255,40,25,.95)) drop-shadow(0 0 6px rgba(255,30,20,.5)); }
.rline.grey path { stroke: #a39e94; stroke-width: 2.0; }
.rline.grey { filter: drop-shadow(0 0 2px rgba(0,0,0,.85)); }
.rglow { mix-blend-mode: screen; }
.rglow path { fill: none; stroke: #ff3a2a; stroke-linecap: butt; stroke-linejoin: round; }
"""
NB = 21     # opacity steps along a line (step 0 is not drawn)
_RT = ('if (!window.__acvT) { window.__acvT = []; window.__acvDraw = (time) => { for (const it of window.__acvT) { '
       'const k = Math.max(0, Math.min(it.n - 1, Math.round((time - it.t0) * it.fps))); it.draw(k, time - it.t0); } }; '
       'window.addEventListener("hf-seek", (e) => window.__acvDraw(e.detail.time)); }')
_LINE = ('if (!window.__acvLine) window.__acvLine = (P, m, r, fa, fe, C, G) => { const nb = C.length; const d = new Array(nb).fill(""); '
         'const sm = (x) => { x = Math.min(Math.max(x, 0), 1); return x*x*(3-2*x); }; '
         'const op = (f) => { let o = 1; if (fa > 0 && f < fa) o *= Math.max(0.05, sm(f / fa)); if (fe > 0 && f > 1 - fe) o *= sm((1 - f) / fe); return o; }; '
         'const last = r * (m - 1); let pb = -1; '
         'for (let i = 0; i < m - 1 && i < last; i++) { const x0 = P[2*i], y0 = P[2*i+1], x1 = P[2*i+2], y1 = P[2*i+3]; '
         'if (x0 < -9000 || x1 < -9000) { pb = -1; continue; } const u = Math.min(1, last - i); '
         'const xe = x0 + (x1 - x0) * u, ye = y0 + (y1 - y0) * u; const b = Math.round(op((i + 0.5 * u) / (m - 1)) * (nb - 1)); '
         'if (b <= 0) { pb = -1; continue; } if (b !== pb) d[b] += "M" + x0.toFixed(1) + " " + y0.toFixed(1); '
         'd[b] += "L" + xe.toFixed(1) + " " + ye.toFixed(1); pb = b; } '
         'for (let b = 0; b < nb; b++) { C[b].setAttribute("d", d[b]); if (G) G[b].setAttribute("d", d[b]); } };')


# ---------------- the people on a route (user, 2026-12-19: "Those maps route should also show the movements of these
# people") ----------------
# A small group of dots walks ahead of the line, and the line is the trail they leave (it ends at the last walker): the armed men in the route colour, the hostages
# in warm white with a faint halo, in the middle of the column. Bunched at the start (they all left from one place),
# stretched out on the way, gone where the line fades out (we lose them). Each dot sways a little, so they read as
# people walking, not a symbol. Counts come from the research (say "about", and show the spread when accounts differ).
CSS += """
.rparty circle { stroke: rgba(0,0,0,.55); stroke-width: .6; }
.rparty .g { fill: #ff9a80; }
.rparty .h { fill: #fff3e2; }
.rparty .hh { fill: rgba(255,238,210,.38); stroke: none; }
.ptag { position: absolute; left: 0; top: 0; width: 0; height: 0; pointer-events: none; will-change: transform; }
.ptag .tag { position: absolute; left: 16px; top: -46px; white-space: nowrap; }
"""
_PARTY = ('if (!window.__acvParty) window.__acvParty = (P, m, r, fa, fe, E, HH, T, lt, sp, kinds) => { '
          'const sm = (x) => { x = Math.min(Math.max(x, 0), 1); return x*x*(3-2*x); }; '
          'const op = (f) => { let o = 1; if (fa > 0 && f < fa) o *= Math.max(0.05, sm(f / fa)); if (fe > 0 && f > 1 - fe) o *= sm((1 - f) / fe); return o; }; '
          'let head = Math.min(r, 1) * (m - 1); let s = Math.min(m - 2, Math.floor(head)); const u = head - s; '
          'const ok = (k) => P[2*k] > -9000; '
          'const st = { x: ok(s) && ok(s+1) ? P[2*s] + (P[2*s+2] - P[2*s]) * u : -9999, y: ok(s) && ok(s+1) ? P[2*s+1] + (P[2*s+3] - P[2*s+1]) * u : -9999, s: s }; '
          'const go = r > 0.002 ? op(head / (m - 1)) * Math.min(1, r / 0.015) : 0; '
          'const back = (want) => { while (want > 1e-6 && st.s >= 0) { const ax = P[2*st.s], ay = P[2*st.s+1]; '
          'if (ax < -9000 || st.x < -9000) { st.x = ax; st.y = ay; st.s--; want -= sp; continue; } '
          'const dl = Math.hypot(st.x - ax, st.y - ay); '
          'if (dl >= want) { const f = want / dl; st.x += (ax - st.x) * f; st.y += (ay - st.y) * f; return; } '
          'want -= dl; st.x = ax; st.y = ay; st.s--; } }; '
          'let cx = 0, cy = 0, cn = 0, hi = 0; '
          'for (let j = 0; j < E.length; j++) { if (j > 0) back(sp); '
          'const k = Math.max(0, Math.min(m - 2, st.s)); let dx = P[2*k+2] - P[2*k], dy = P[2*k+3] - P[2*k+1]; '
          'const dn = Math.hypot(dx, dy) || 1; dx /= dn; dy /= dn; if (!(Math.abs(dx) < 2)) { dx = 1; dy = 0; } '
          'const lat = (((j * 7919) % 13) / 12 - 0.5) * 7.5, bob = 0.55 * Math.sin(lt * 3.1 + j * 1.9) + (st.s < 0 ? (((j * 4513) % 11) / 10 - 0.5) * sp * 1.6 : 0); '
          'const x = st.x + dx * bob - dy * lat, y = st.y + dy * bob + dx * lat; const vis = st.x > -9000; '
          'E[j].setAttribute("cx", x.toFixed(1)); E[j].setAttribute("cy", y.toFixed(1)); E[j].style.opacity = vis ? go : 0; '
          'if (kinds[j] === "h" && HH[hi]) { HH[hi].setAttribute("cx", x.toFixed(1)); HH[hi].setAttribute("cy", y.toFixed(1)); HH[hi].style.opacity = vis ? go : 0; hi++; } '
          'if (vis) { cx += x; cy += y; cn++; } } '
          'if (T) { if (cn) { T.style.transform = "translate3d(" + (cx / cn).toFixed(1) + "px," + (cy / cn).toFixed(1) + "px,0)"; T.style.opacity = go; } else T.style.opacity = 0; } };')


def _party_layer(gid, party, label, label_at, t0):
    """party = (armed men ahead, hostages, armed men behind); label = one-line tag that follows the group,
    shown between label_at = (in, out) seconds."""
    a, h, b = party
    kinds = "g" * a + "h" * h + "g" * b
    solo = len(kinds) == 1          # one person alone (Nagappa's escape): a little bigger, so he reads
    halos = "".join(f'<circle class="hh" r="{6.5 if solo else 4.2}" cx="-50" cy="-50" style="opacity:0"/>' for _ in range(h))
    dots = "".join(f'<circle class="{k}" r="{3.2 if solo else (2.4 if k == "h" else 1.9)}" cx="-50" cy="-50" style="opacity:0"/>' for k in kinds)
    html = f'<svg class="mapsvg rparty" id="{gid}p" viewBox="0 0 1920 1080"><g>{halos}</g><g class="pd">{dots}</g></svg>'
    js = []
    if label:
        html += (f'<div class="ptag" id="{gid}pt" style="opacity:0"><div id="{gid}pti" style="opacity:0"><div class="tag small">'
                 f'<div class="row"><div class="edge"></div><span class="t">{label}</span></div></div></div></div>')
        li, lo = label_at
        js.append(f'tl.to("#{gid}pti", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + li:.4f});')
        if lo is not None:
            js.append(f'tl.to("#{gid}pti", {{opacity: 0, duration: 0.5, ease: "power1.inOut"}}, {t0 + lo:.4f});')
    return html, js, kinds


def _line_layer(gid, frames, m, rv, fade, fade_end, grey, letter, letter_at, gw, glow, t0, fps, out,
                party=None, party_sp=None, party_label=None, party_label_at=(0.0, None)):
    """frames: per frame, flat [x0, y0, x1, y1, ...] screen points (hidden -9999); gw: per frame glow width (px)."""
    paths = "".join(f'<path style="opacity:{b / (NB - 1):.3f}"/>' for b in range(NB))
    use_glow = (not grey) and glow > 0
    html = ""
    if use_glow:
        html += (f'<svg class="mapsvg rglow" id="{gid}g" viewBox="0 0 1920 1080" style="opacity:{glow}"><defs>'
                 f'<filter id="{gid}b" filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">'
                 f'<feGaussianBlur stdDeviation="8"/></filter></defs><g filter="url(#{gid}b)">{paths}</g></svg>')
    html += f'<svg class="mapsvg rline{" grey" if grey else ""}" id="{gid}" viewBox="0 0 1920 1080"><g>{paths}</g></svg>'
    li = int(round(letter_at * (m - 1)))
    if letter:
        html += (f'<svg class="mapsvg" viewBox="0 0 1920 1080"><g class="rl" id="{gid}l" style="opacity:0"><circle cx="0" cy="0" r="17"/>'
                 f'<text x="0" y="1">{letter}</text></g></svg>')
    pjs = []; kinds = ""
    if party:
        ph, pjs, kinds = _party_layer(gid, party, party_label, party_label_at, t0)
        html += ph
    D = "[" + ",".join("[" + ",".join(f"{v:.1f}" for v in fr) + "]" for fr in frames) + "]"
    Wj = "[" + ",".join(f"{w:.1f}" for w in gw) + "]"
    Sj = "[" + ",".join(f"{v:.2f}" for v in (party_sp or [5.0])) + "]"
    js = [_RT, _LINE] + ([_PARTY] if party else []) + [
          f"{{ const D = {D}; const W = {Wj}; const C = document.querySelectorAll('#{gid} path'); "
          f"const G = {f'document.querySelectorAll(' + chr(39) + '#' + gid + 'g path' + chr(39) + ')' if use_glow else 'null'}; "
          f"const B = {f'document.querySelector(' + chr(39) + '#' + gid + 'b feGaussianBlur' + chr(39) + ')' if use_glow else 'null'}; "
          f"const L = document.getElementById('{gid}l'); const rv = {rv}; "
          + (f"const PE = document.querySelectorAll('#{gid}p .pd circle'); const PH = document.querySelectorAll('#{gid}p .hh'); "
             f"const PT = document.getElementById('{gid}pt'); const S = {Sj}; const PK = '{kinds}'; " if party else "") +
          f"window.__acvT.push({{ t0: {t0:.4f}, n: D.length, fps: {fps}, draw: (k, lt) => {{ const P = D[k]; const r = rv(lt); "
          + ("const sp = S[Math.min(k, S.length - 1)]; let Lt = 0; for (let i = 0; i < " + str(m - 1) + "; i++) { if (P[2*i] > -9000 && P[2*i+2] > -9000) "
             "Lt += Math.hypot(P[2*i+2] - P[2*i], P[2*i+3] - P[2*i+1]); } const dl = Lt > 0 ? (PE.length - 1) * sp / Lt : 0; "
             "const rp = Math.min(1, r * (1 + dl)), rl = Math.max(0, rp - dl); " if party else "const rl = r; ") +
          f"window.__acvLine(P, {m}, rl, {fade}, {fade_end}, C, G); "
          + (f"window.__acvParty(P, {m}, rp, {fade}, {fade_end}, PE, PH, PT, lt, sp, PK); " if party else "") +
          "if (G) { const w = W[Math.min(k, W.length - 1)]; for (const g of G) g.style.strokeWidth = w; B.setAttribute('stdDeviation', (w * 0.42).toFixed(1)); } "
          f"if (L) {{ const x = P[2*{li}], y = P[2*{li}+1]; L.setAttribute('transform', 'translate(' + x + ',' + y + ')'); "
          f"L.style.opacity = (x < -9000 || r < {letter_at}) ? 0 : Math.min(1, (r - {letter_at}) / 0.04); }} }} }}); }}"]
    js.extend(pjs)
    sel = f"#{gid}" + (f", #{gid}l" if letter else "") + (f", #{gid}p, #{gid}pt" if party else "")
    js.extend(_out(sel, out, t0))
    if use_glow and out:
        t, o = (out, 0.0) if isinstance(out, (int, float)) else out
        js.extend(_out(f"#{gid}g", (t, o * glow), t0))
    return html, js


def route(rid, pts, start=0.6, dur=2.0, spacing=14.0, r=3.4, fade=0.3, grey=False, letter=None, letter_at=0.5, out=None,
          style="line", glow_px=22.0, glow=0.5, party=None, party_px=2.6, party_label=None, party_label_at=(0.0, None)):
    """Route that draws on from its first point: a softly lit line (default) or style="dots" (the first look).
    fade = the share of the length that fades in at the start (the direction is unknown there); 0 for a route whose
    start is on record. letter = route letter on the line. out = (time, opacity): the route steps back (dims, or
    goes at 0) when the next thing comes in. glow_px / glow: width (px) and strength of the light on the ground;
    grey routes (a version no eyewitness report backs) get no glow.
    party = (armed men ahead, hostages, armed men behind): the people walking at the head of the line, party_px
    apart; party_label = a one-line tag that follows them, shown from party_label_at[0] to [1] (None = stays)."""
    if style == "line":
        def lay_line(sid, t0, fps):
            dots, _ = _resample(pts, 5.0)
            flat = []
            for x, y, f, vis in dots:
                flat += [x, y] if vis else [-9999.0, -9999.0]
            rv = _ease_keys([(start, 0.0), (start + dur, 1.0)])
            return _line_layer(f"{sid}{rid}", [flat], len(dots), rv, fade, 0.0, grey, letter, letter_at, [glow_px], glow, t0, fps, out,
                               party, [party_px], party_label, party_label_at)
        return lay_line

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
        js.extend(_out(f"#{gid}, #{gid}l" if letter else f"#{gid}", out, t0))
        return html + "</svg>", js
    return lay


def zone(zid, rings, start=0.2, dur=0.8, hatch=14, angle=-38, out=None):
    """Hatched zone with a thin neon edge: rings = outlines in screen points (Blender drapes them on the terrain)."""
    def lay(sid, t0, fps):
        d = " ".join("M " + " L ".join(f"{p[0]:.1f} {p[1]:.1f}" for p in ring) + " Z" for ring in rings)
        gid = f"{sid}{zid}"
        html = (f'<svg class="mapsvg zone" id="{gid}" viewBox="0 0 1920 1080" style="opacity:0"><defs>'
                f'<pattern id="{gid}h" width="{hatch}" height="{hatch}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})">'
                f'<line x1="0" y1="0" x2="0" y2="{hatch}" class="hl"/></pattern></defs>'
                f'<path d="{d}" class="zsoft"/><path d="{d}" fill="url(#{gid}h)"/><path d="{d}" class="zedge"/></svg>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: {dur}, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
    return lay


def version(letter, who):
    """Head line of a VERSION card: the letter in red, then who says it."""
    return f'<span class="vr">VERSION {letter}</span> &middot; {who}'


def card(cid, x, y, head, rows=(), fn=None, start=2.9, small=True, out=None):
    """Typewriter card (black box, rough white edge): a head line, indented rows, an optional red footnote number."""
    def lay(sid, t0, fps):
        fnh = f'<span class="fn">{fn}</span>' if fn else ""
        rr = "".join(f'<div class="row sub"><div class="edge"></div><span class="t">{t}</span></div>' for t in rows)
        gid = f"{sid}{cid}"
        html = (f'<div class="tag{" small" if small else ""}" id="{gid}" style="left:{x}px;top:{y}px;opacity:0">'
                f'<div class="row"><div class="edge"></div><span class="t">{head}{fnh}</span></div>{rr}</div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.45, ease: "power2.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
    return lay


def place(pid, x, y, text, side="right", start=2.2, out=None):
    """Small red neon dot for a place on record, its name beside it (no lead line)."""
    def lay(sid, t0, fps):
        pos = "left:18px" if side == "right" else "right:18px"
        gid = f"{sid}{pid}"
        html = (f'<div class="pin" id="{gid}" style="transform:translate({x:.1f}px,{y:.1f}px);opacity:0"><div class="mk small"></div>'
                f'<div class="tag small" style="{pos};top:-21px"><div class="row"><div class="edge"></div><span class="t">{text}</span></div></div></div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
    return lay


def label(lid, x, y, text, rows=(), start=1.0, out=None):
    """Tag centred on a point, no marker (an area's name)."""
    def lay(sid, t0, fps):
        rr = "".join(f'<div class="row sub"><div class="edge"></div><span class="t">{t}</span></div>' for t in rows)
        gid = f"{sid}{lid}"
        html = (f'<div class="pin" id="{gid}" style="transform:translate({x:.1f}px,{y:.1f}px);opacity:0"><div class="tag small ctr mid">'
                f'<div class="row"><div class="edge"></div><span class="t">{text}</span></div>{rr}</div></div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.5, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
    return lay


def day_tag(text, x=74, y=184):
    """The chapter's second clock (DAY n OF 108), a smaller tag under the days-left box. Put it in "top"."""
    def lay(sid, t0, fps):
        return (f'<div class="tag small dayn" style="left:{x}px;top:{y}px"><div class="row"><div class="edge"></div>'
                f'<span class="t">{text}</span></div></div>'), []
    return lay


# ---------------- colour themes (user, 2026-12-18: samples in teal + orange, yellow, mustard, orange-yellow) ----------------
TEAL_GRADE = """
.grade::after { content: ""; position: absolute; inset: 0; background: rgba(0,72,82,.42); mix-blend-mode: screen; }
.grade::before { content: ""; position: absolute; inset: 0; background: rgba(255,150,80,.10); mix-blend-mode: soft-light; }
"""
GPT_EXTRA = """
.neon { font-family: "Courier Prime"; font-weight: 700; font-size: 50px; letter-spacing: .06em; text-transform: uppercase;
        left: 64px; top: 44px; padding: 10px 22px 12px; border-radius: 7px; -webkit-text-stroke: 0; color: #ffb547;
        background: rgba(8,14,13,.62); border: 2px solid rgba(244,163,64,.92); filter: none;
        text-shadow: 0 0 5px rgba(255,170,70,.85), 0 0 16px rgba(244,140,40,.45);
        box-shadow: 0 0 9px rgba(244,163,64,.6), 0 0 26px rgba(244,140,40,.22), inset 0 0 12px rgba(244,163,64,.22); }
.days { top: 140px; }
.mk::before { background: radial-gradient(circle at 50% 50%, #ffffff 0%, #fff3ec 20%, #ff9a80 40%, #ff3a26 64%, #d8160c 100%);
  box-shadow: 0 0 0 1px rgba(70,0,0,.30), 0 0 5px 2px rgba(255,50,32,.95), 0 0 14px 5px rgba(255,36,20,.48), 0 0 32px 10px rgba(255,30,18,.16); }
.mk::after { border: 2px solid rgba(255,58,38,.85); box-shadow: 0 0 8px rgba(255,40,24,.6), inset 0 0 6px rgba(255,40,24,.35); }
"""
THEMES = {   # name: (accent rgb: the date, routes, letters, version text; zone rgb or None = accent; extra css)
    "red": ((255, 58, 42), None, ""),
    "teal_orange": ((255, 128, 46), (52, 212, 198), TEAL_GRADE),
    "yellow": ((255, 218, 46), None, ""),
    "mustard": ((226, 170, 36), None, ""),
    "amber": ((255, 168, 40), None, ""),
    "forest_amber": ((244, 163, 64), (57, 127, 120), TEAL_GRADE),
    # ChatGPT's palette (user, 2026-12-19: "Lets use those colors as ChatGPT has given"): amber routes and date, a quiet
    # teal zone, the date in a thin amber box as in its kidnap-night frame. No CSS grade: the plates get their colour
    # from acv_grade.py ("gpt_night"), so the blacks stay black.
    "gpt": ((244, 163, 64), (57, 127, 120), GPT_EXTRA),   # ChatGPT's pick 2026-12-19 ("Sathyamangalam: deep forest + amber"), for comparison
}


def theme_css(name):
    """CSS that recolours the Look V1 date, markers, zones, routes and VERSION text. Add it after CSS."""
    if name == "red":
        return ""
    a, z, extra = THEMES[name]
    z = z or a
    A = ",".join(map(str, a)); Z = ",".join(map(str, z))
    hi = ",".join(str(min(255, int(c + (255 - c) * 0.35))) for c in a)       # a paler core for small dots and text
    return f"""
/* theme: {name} */
.neon {{ color: rgba({A},.34); -webkit-text-stroke: 1.6px rgb({A}); filter: drop-shadow(0 0 3px rgba({A},.8)) drop-shadow(0 0 11px rgba({A},.5)) drop-shadow(0 0 26px rgba({A},.26)); }}
.mk::before {{ background: rgb({hi}); box-shadow: 0 0 4px 2px rgb({A}), 0 0 18px 6px rgba({A},.85), 0 0 50px 16px rgba({A},.35); }}
.mk::after {{ border-color: rgb({A}); box-shadow: 0 0 10px rgba({A},.9), 0 0 26px rgba({A},.5), inset 0 0 10px rgba({A},.6); }}
.zone .zsoft {{ fill: rgba({Z},.035); }}
.zone .hl {{ stroke: rgb({Z}); }}
.zone .zedge {{ stroke: rgb({Z}); filter: drop-shadow(0 0 4px rgba({Z},.8)); }}
.rt circle {{ fill: rgb({hi}); }}
.rt {{ filter: drop-shadow(0 0 2px rgba({A},.95)) drop-shadow(0 0 7px rgba({A},.55)); }}
.rl circle {{ stroke: rgb({A}); filter: drop-shadow(0 0 5px rgba({A},.7)); }}
.rline path {{ stroke: rgb({hi}); }}
.rline {{ filter: drop-shadow(0 0 2px rgba({A},.95)) drop-shadow(0 0 6px rgba({A},.5)); }}
.rglow path {{ stroke: rgb({A}); }}
.rparty .g {{ fill: rgb({hi}); }}
.vr, .fn {{ color: rgb({hi}); }}
{extra}"""


CSS += """
.mklayer { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; }
.pinglow { position: absolute; border-radius: 50%; mix-blend-mode: screen; pointer-events: none;
           background: radial-gradient(circle, rgba(255,70,50,.62) 0%, rgba(255,40,25,.30) 28%, rgba(255,25,15,.10) 52%, rgba(255,20,10,0) 72%); }
.side { position: absolute; width: 0; height: 0; }
.mkbox { position: absolute; pointer-events: none; }
.side .tag { top: -24px; }
"""


def split_shadow(full_png, obj_png, out_png):
    """The marker's shadow alone (its layer minus the marker), so the marker can drop in while its shadow fades in."""
    from PIL import Image
    import numpy as np
    full = np.asarray(Image.open(full_png).convert("RGBA")).astype(np.float32)
    obj = np.asarray(Image.open(obj_png).convert("RGBA")).astype(np.float32)
    full[..., 3] *= 1 - obj[..., 3] / 255.0
    Image.fromarray(full.clip(0, 255).astype(np.uint8)).save(out_png)


def fade_shadow(img, foot, tip, keep=0.25, floor=0.35):
    """Soften a marker's long low-sun shadow with distance from its foot (PIL RGBA image; foot and tip in its own
    pixels). Full strength up to `keep` of the way to the tip, then down to `floor` at the tip. Only shadow pixels
    (near black, not red) change, so a flag's cloth shadow far up the hill no longer floats there like a smudge."""
    import numpy as np
    from PIL import Image
    a = np.asarray(img.convert("RGBA")).astype(np.float32)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    shadow = (al > 0) & (lum < 40) & (r < 1.5 * g + 20)
    fx, fy = foot; ux, uy = tip[0] - fx, tip[1] - fy; L2 = ux * ux + uy * uy
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    t = ((xx - fx) * ux + (yy - fy) * uy) / L2
    k = np.clip((t - keep) / (1 - keep), 0, 1)
    f = 1 - (1 - floor) * k
    a[..., 3] = np.where(shadow, al * f, al)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def pin3d(mid, obj_src, shadow_src, ball, ball_px=44, start=0.8, drop=110, glow=True, out=None):
    """A Blender pin layer (blender/veerappan/kidnap/markers.py): it drops in and sticks, its shadow comes in as it
    lands, then the ball glows softly. obj_src / shadow_src: full-frame transparent PNGs under assets/."""
    def lay(sid, t0, fps):
        gid = f"{sid}{mid}"; gs = ball_px * 3.4
        html = (f'<img class="mklayer" id="{gid}s" src="{shadow_src}" style="opacity:0">'
                f'<img class="mklayer" id="{gid}o" src="{obj_src}" style="opacity:0">')
        js = [f'tl.set("#{gid}o", {{y: -{drop}, opacity: 0}}, {t0:.4f});',
              f'tl.to("#{gid}o", {{opacity: 1, duration: 0.12, ease: "none"}}, {t0 + start:.4f});',
              f'tl.to("#{gid}o", {{y: 0, duration: 0.42, ease: "power3.in"}}, {t0 + start:.4f});',
              f'tl.to("#{gid}o", {{y: -5, duration: 0.09, ease: "power1.out", yoyo: true, repeat: 1}}, {t0 + start + 0.42:.4f});',
              f'tl.to("#{gid}s", {{opacity: 1, duration: 0.5, ease: "power1.in"}}, {t0 + start + 0.05:.4f});']
        if glow:
            html += (f'<div class="pinglow" id="{gid}g" style="left:{ball[0] - gs / 2:.1f}px;top:{ball[1] - gs / 2:.1f}px;'
                     f'width:{gs:.0f}px;height:{gs:.0f}px;opacity:0"></div>')
            js += [f'tl.to("#{gid}g", {{opacity: 1, duration: 0.6, ease: "power1.out"}}, {t0 + start + 0.45:.4f});',
                   f'tl.to("#{gid}g", {{opacity: 0.55, scale: 0.9, duration: 1.3, ease: "sine.inOut", yoyo: true, repeat: 9}}, {t0 + start + 1.05:.4f});']
        js += _out(f"#{gid}o, #{gid}s" + (f", #{gid}g" if glow else ""), out, t0)
        return html, js
    return lay


def flag3d(mid, foot, src=None, frames=None, box=(0, 0), start=0.8, until=None, out=None):
    """A Blender flag layer (blender/veerappan/kidnap/markers.py): it rises out of the ground at its foot, then flies.
    src: one held frame (a full-frame transparent PNG). frames: the flying flag as a list of PNGs (all one size,
    cropped to the flag and its shadow, top left at box), played back and forth at the film's frame rate until
    `until` (seconds into the scene; default: 30 s). A picture sequence rather than a video, so the flag stays inside
    the scene's layers: above the routes drawn on the ground, below the labels."""
    def lay(sid, t0, fps):
        gid = f"{sid}{mid}"
        x, y = box
        org = f"transform-origin:{foot[0] - x:.1f}px {foot[1] - y:.1f}px"
        if frames:
            imgs = "".join(f'<img id="{gid}f{i}" src="{f}" style="position:absolute;left:0;top:0;opacity:{1 if i == 0 else 0}">'
                           for i, f in enumerate(frames))
        else:
            imgs = f'<img src="{src}" style="position:absolute;left:0;top:0">'
        html = f'<div class="mkbox" id="{gid}" style="left:{x:.1f}px;top:{y:.1f}px;{org};opacity:0">{imgs}</div>'
        js = [f'tl.set("#{gid}", {{scale: 0.15}}, {t0:.4f});',
              f'tl.to("#{gid}", {{opacity: 1, duration: 0.2, ease: "none"}}, {t0 + start:.4f});',
              f'tl.to("#{gid}", {{scale: 1, duration: 0.55, ease: "back.out(1.6)"}}, {t0 + start:.4f});']
        if frames:
            n = len(frames)
            seq = list(range(n)) + list(range(n - 2, 0, -1))          # forward, then back, without repeating the ends
            end = until if until is not None else 30.0
            cur, k = 0, 1
            while start + k / fps <= end:
                t = t0 + start + (k - 0.5) / fps                       # half a frame early, so each capture sees its frame
                nxt = seq[k % len(seq)]
                js.append(f'tl.set("#{gid}f{cur}", {{opacity: 0}}, {t:.6f}); tl.set("#{gid}f{nxt}", {{opacity: 1}}, {t:.6f});')
                cur, k = nxt, k + 1
        return html, js + _out(f"#{gid}", out, t0)
    return lay


def side_label(lid, x, y, text, side="left", start=1.0, out=None):
    """One-line tag beside a point (no dot, no lead): for a place that already has a pin or a flag."""
    def lay(sid, t0, fps):
        gid = f"{sid}{lid}"
        pos = "right:14px" if side == "left" else "left:14px"
        html = (f'<div class="side" id="{gid}" style="left:{x:.1f}px;top:{y:.1f}px;opacity:0"><div class="tag small" style="{pos}">'
                f'<div class="row"><div class="edge"></div><span class="t">{text}</span></div></div></div>')
        return html, [f'tl.to("#{gid}", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
    return lay


# ---------------- heartbeat dot (user, 2026-12-18: "just a small red dot but its outer circle pulsating slowly like a heart beat, it shouldn't cover too much of the map") ----------------
CSS += """
.beacon { position: absolute; width: 0; height: 0; pointer-events: none; }
.beacon .bd { position: absolute; border-radius: 50%; background: #ff2f22;
              box-shadow: 0 0 0 1px rgba(70,0,0,.55), 0 0 5px 1px rgba(255,40,25,.85), 0 0 12px 2px rgba(255,30,20,.35); }
/* the dot's core (user, 2026-12-19: "we still use the pulsating one but with inner red to white glow as exactly shown in
   the image", ChatGPT's kidnap-night frame): white-hot in the middle, red at the rim, a soft red glow on the map */
.beacon .bd { background: radial-gradient(circle at 50% 50%, #ffffff 0%, #fff3ec 20%, #ff9a80 40%, #ff3a26 64%, #d8160c 100%);
              box-shadow: 0 0 0 1px rgba(70,0,0,.30), 0 0 5px 2px rgba(255,50,32,.95), 0 0 14px 5px rgba(255,36,20,.48), 0 0 32px 10px rgba(255,30,18,.16); }
.beacon .bw { position: absolute; overflow: visible; filter: drop-shadow(0 0 3px rgba(255,40,25,.85)); }
.beacon .br { position: absolute; border-radius: 50%; box-sizing: border-box; border: 1.6px solid #ff3a2a; opacity: .5;
              will-change: transform, opacity; box-shadow: 0 0 5px rgba(255,40,25,.7), inset 0 0 4px rgba(255,40,25,.4); }
"""


def beacon(bid, x, y, start=0.8, period=None, until=None, out=None, dot=10, ring=26, mode="ripple", reach=22):
    """A small red dot that marks a place without covering the map. It stays red whatever the colour theme.
    mode "ripple" (the user's pick, 2026-12-18: "The outer circle should be leaving out slowly and fading out followed
    by another"): a thin ring comes out of the dot, drifts slowly outwards to `reach` px (44 px across) while it
    fades away, and as it goes the next one comes out; one ring every `period` seconds (default 2.8).
    mode "heartbeat" (the step before): a ring around the dot that beats, strong then soft, every `period` (2.4)."""
    def lay(sid, t0, fps):
        gid = f"{sid}{bid}"
        dot_html = f'<div class="bd" style="left:{-dot / 2:.1f}px;top:{-dot / 2:.1f}px;width:{dot}px;height:{dot}px"></div>'
        end = until if until is not None else 30.0
        js = [f'tl.to("#{gid}", {{opacity: 1, duration: 0.35, ease: "power1.out"}}, {t0 + start:.4f});']
        if mode == "ripple":
            per = period or 2.8
            r0 = dot / 2 + 1.5
            n = 2                                                   # two rings take turns (one fading out, one coming)
            box = reach * 2 + 16
            circles = "".join(f'<circle id="{gid}c{k}" r="{r0:.1f}" fill="none" stroke="#ff3a2a" stroke-width="1.6" style="opacity:0"/>'
                              for k in range(n))
            html = (f'<div class="beacon" id="{gid}" style="left:{x:.1f}px;top:{y:.1f}px;opacity:0">'
                    f'<svg class="bw" width="{box}" height="{box}" viewBox="{-box / 2} {-box / 2} {box} {box}" '
                    f'style="left:{-box / 2}px;top:{-box / 2}px">{circles}</svg>{dot_html}</div>')
            t, k = start + 0.5, 0
            while t < end:
                T = t0 + t; c = f"#{gid}c{k % n}"
                js += [f'tl.set("{c}", {{attr: {{r: {r0:.1f}}}, opacity: 0}}, {T:.4f});',
                       f'tl.to("{c}", {{attr: {{r: {reach}}}, duration: {per:.3f}, ease: "sine.out"}}, {T:.4f});',
                       f'tl.to("{c}", {{opacity: 0.95, duration: 0.3, ease: "power1.out"}}, {T:.4f});',
                       f'tl.to("{c}", {{opacity: 0, duration: {per - 0.3:.3f}, ease: "none"}}, {T + 0.3:.4f});']
                t += per; k += 1
            return html, js + _out(f"#{gid}", out, t0)
        per = period or 2.4
        html = (f'<div class="beacon" id="{gid}" style="left:{x:.1f}px;top:{y:.1f}px;opacity:0">'
                f'<div class="br" id="{gid}r" style="left:{-ring / 2:.1f}px;top:{-ring / 2:.1f}px;width:{ring}px;height:{ring}px"></div>'
                f'{dot_html}</div>')
        js = [f'tl.set("#{gid}r", {{scale: 0.5, force3D: true}}, {t0:.4f});'] + js + \
             [f'tl.to("#{gid}r", {{scale: 1, duration: 0.6, ease: "power2.out"}}, {t0 + start:.4f});']
        k = per / 1.3                          # the beat's shape was drawn for 1.3 s; stretch it to the period
        t = start + 0.7
        while t + 0.9 * k <= end:
            T = t0 + t
            js += [f'tl.to("#{gid}r", {{scale: 1.45, opacity: 1, duration: {0.13 * k:.3f}, ease: "power2.out"}}, {T:.4f});',
                   f'tl.to("#{gid}r", {{scale: 1, opacity: 0.55, duration: {0.2 * k:.3f}, ease: "power2.in"}}, {T + 0.13 * k:.4f});',
                   f'tl.to("#{gid}r", {{scale: 1.25, opacity: 0.85, duration: {0.11 * k:.3f}, ease: "power2.out"}}, {T + 0.36 * k:.4f});',
                   f'tl.to("#{gid}r", {{scale: 1, opacity: 0.5, duration: {0.42 * k:.3f}, ease: "power1.inOut"}}, {T + 0.47 * k:.4f});']
            t += per
        return html, js + _out(f"#{gid}", out, t0)
    return lay


# ---------------- tracked layers: the same grammar on a moving camera (2026-12-19, Veerappan CH10 plates) ----------------
# Points come from blender/veerappan/kidnap/render_plate.py "track" mode: for every frame, [x, y, visible] in 1920x1080.
# The layers redraw themselves from the timeline time in HyperFrames' hf-seek listener (frames render out of order,
# so nothing depends on the previous frame). Put R.track_runtime() first in the first scene's "under" list and
# R.track_kick() last in the last scene's "top" list. Routes are dotted at fixed spacing ON THE GROUND (every
# `step` track points), so the dots stay glued to the map while the camera moves.
TRACK_CSS = """
.tlay { position: absolute; left: 0; top: 0; will-change: transform; }
"""
CSS += TRACK_CSS


def _enc(frames_pts):
    """frames x points x [x, y, v] -> JS array of flat per-frame arrays, hidden points as -9999."""
    rows = []
    for pts in frames_pts:
        rows.append("[" + ",".join(f"{p[0]:.1f},{p[1]:.1f}" if p[2] else "-9999,-9999" for p in pts) + "]")
    return "[" + ",".join(rows) + "]"


def track_runtime():
    """the one hf-seek listener that redraws every tracked layer on the page (the line layers install it themselves)."""
    def lay(sid, t0, fps):
        return "", [_RT]
    return lay


def track_kick():
    """draw frame 0 once everything is registered (put it last)."""
    def lay(sid, t0, fps):
        return "", ["window.__acvDraw && window.__acvDraw(0);"]
    return lay


def _ease_keys(keys):
    """JS function lt -> fraction from [(time, fraction), ...], smootherstep between keys."""
    ks = ",".join(f"[{t:.4f},{f:.4f}]" for t, f in keys)
    return (f"((K) => (t) => {{ if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) {{ if (t <= K[i][0]) {{ "
            f"let u = (t - K[i-1][0]) / (K[i][0] - K[i-1][0]); u = u*u*u*(u*(u*6-15)+10); return K[i-1][1] + (K[i][1] - K[i-1][1]) * u; }} }} "
            f"return K[K.length-1][1]; }})([{ks}])")


def troute(rid, track, start=0.6, dur=2.0, reveal=None, step=2, r=3.4, fade=0.0, fade_end=0.0, grey=False,
           letter=None, letter_at=0.5, out=None, style="line", glow_m=260.0, glow=0.5, step_m=60.0,
           party=None, party_m=55.0, party_label=None, party_label_at=(0.0, None)):
    """Route on a moving camera. track = per frame, the route's ground points (step_m apart) as [x, y, v].
    Draws on from its first point between start and start+dur (or along reveal = [(time, fraction), ...]);
    fade = share of the length fading in at the start, fade_end = share fading out at the end (we lose them).
    style "line" (default): the softly lit line; its ground glow is glow_m metres wide on the ground (from the
    track's own spacing each frame, 12-44 px). style "dots": dots every `step` track points.
    party = (armed men ahead, hostages, armed men behind) walking at the head of the line, party_m metres apart on
    the ground (2.4-4.5 px on screen); party_label / party_label_at as in route()."""
    if style == "line":
        def lay_line(sid, t0, fps):
            import statistics
            frames, gw, psp = [], [], []
            for fr in track:
                frames.append([v for p in fr for v in ((p[0], p[1]) if p[2] else (-9999.0, -9999.0))])
                seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(fr[:-1], fr[1:]) if a[2] and b[2]]
                ppm = statistics.median(seg) / step_m if seg else (gw and gw[-1] / glow_m) or 0.08
                gw.append(min(44.0, max(12.0, glow_m * ppm)))
                psp.append(min(4.5, max(2.4, party_m * ppm)))
            rv = _ease_keys(reveal) if reveal else _ease_keys([(start, 0.0), (start + dur, 1.0)])
            return _line_layer(f"{sid}{rid}", frames, len(track[0]), rv, fade, fade_end, grey, letter, letter_at, gw, glow, t0, fps, out,
                               party, psp, party_label, party_label_at)
        return lay_line

    def lay(sid, t0, fps):
        pts = [fr[::step] for fr in track]
        m = len(pts[0]); gid = f"{sid}{rid}"
        circles = "".join(f'<circle r="{r}" cx="-50" cy="-50" style="opacity:0"/>' for _ in range(m))
        html = f'<svg class="mapsvg" viewBox="0 0 1920 1080"><g class="rt{" grey" if grey else ""}" id="{gid}">{circles}</g>'
        li = int(round(letter_at * (m - 1)))
        if letter:
            html += (f'<g class="rl" id="{gid}l" style="opacity:0"><circle cx="0" cy="0" r="17"/>'
                     f'<text x="0" y="1">{letter}</text></g>')
        rv = _ease_keys(reveal) if reveal else _ease_keys([(start, 0.0), (start + dur, 1.0)])
        js = [f"{{ const D = {_enc(pts)}; const g = document.getElementById('{gid}'); const C = g.querySelectorAll('circle'); "
              f"const L = document.getElementById('{gid}l'); const rv = {rv}; const m = {m}, fa = {fade}, fe = {fade_end}; "
              "const sm = (x) => { x = Math.min(Math.max(x, 0), 1); return x*x*(3-2*x); }; "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: D.length, fps: {fps}, draw: (k, lt) => {{ const P = D[k]; const r = rv(lt); "
              "for (let i = 0; i < m; i++) { const x = P[2*i], y = P[2*i+1], f = m > 1 ? i/(m-1) : 0; "
              "let o = x < -9000 ? 0 : Math.min(Math.max((r - f) / 0.025, 0), 1); "
              "if (fa > 0 && f < fa) o *= Math.max(0.05, sm(f / fa)); if (fe > 0 && f > 1 - fe) o *= Math.max(0.0, sm((1 - f) / fe)); "
              "C[i].setAttribute('cx', x); C[i].setAttribute('cy', y); C[i].style.opacity = o; } "
              f"if (L) {{ const x = P[2*{li}], y = P[2*{li}+1]; L.setAttribute('transform', 'translate(' + x + ',' + y + ')'); "
              f"L.style.opacity = (x < -9000 || r < {letter_at}) ? 0 : Math.min(1, (r - {letter_at}) / 0.04); }} }} }}); }}"]
        js.extend(_out(f"#{gid}, #{gid}l" if letter else f"#{gid}", out, t0))
        return html + "</svg>", js
    return lay


def tzone(zid, rings_track, start=0.2, dur=0.8, hatch=14, angle=-38, out=None):
    """Hatched zone on a moving camera. rings_track = per ring, per frame, the outline's points [x, y, v]; the hatch
    moves with the zone's centre, so it stays on the ground."""
    def lay(sid, t0, fps):
        gid = f"{sid}{zid}"
        n = len(rings_track[0])
        ds, offs = [], []
        c0 = None
        for k in range(n):
            ds.append(" ".join("M " + " L ".join(f"{p[0]:.1f} {p[1]:.1f}" for p in ring[k]) + " Z" for ring in rings_track))
            allp = [p for ring in rings_track for p in ring[k]]
            cx = sum(p[0] for p in allp) / len(allp); cy = sum(p[1] for p in allp) / len(allp)
            c0 = c0 or (cx, cy); offs.append((cx - c0[0], cy - c0[1]))
        html = (f'<svg class="mapsvg zone" id="{gid}" viewBox="0 0 1920 1080" style="opacity:0"><defs>'
                f'<pattern id="{gid}h" width="{hatch}" height="{hatch}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})">'
                f'<line x1="0" y1="0" x2="0" y2="{hatch}" class="hl"/></pattern></defs>'
                f'<path class="zsoft"/><path fill="url(#{gid}h)"/><path class="zedge"/></svg>')
        dj = "[" + ",".join('"' + d + '"' for d in ds) + "]"
        oj = "[" + ",".join(f"[{a:.1f},{b:.1f}]" for a, b in offs) + "]"
        js = [f"{{ const D = {dj}; const O = {oj}; const s = document.getElementById('{gid}'); const Ps = s.querySelectorAll('path'); "
              f"const pat = document.getElementById('{gid}h'); "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: D.length, fps: {fps}, draw: (k, lt) => {{ for (const p of Ps) p.setAttribute('d', D[k]); "
              f"pat.setAttribute('patternTransform', 'translate(' + O[k][0] + ',' + O[k][1] + ') rotate({angle})'); }} }}); }}",
              f'tl.to("#{gid}", {{opacity: 1, duration: {dur}, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
        return html, js
    return lay


def _follow(gid, track, t0, fps):
    """JS that moves element gid to the tracked point every frame (hidden when the point is)."""
    xs = ",".join(f"{p[0]:.1f},{p[1]:.1f}" if p[2] else "-9999,-9999" for p in track)
    return (f"{{ const D = [{xs}]; const e = document.getElementById('{gid}'); "
            f"window.__acvT.push({{ t0: {t0:.4f}, n: D.length / 2, fps: {fps}, draw: (k) => {{ const x = D[2*k], y = D[2*k+1]; "
            "if (x < -9000) { e.style.visibility = 'hidden'; return; } e.style.visibility = 'visible'; "
            "e.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)'; } }); }")


def tbeacon(bid, track, start=0.8, period=None, until=None, out=None, dot=10, ring=26, reach=22):
    """The place marker (red dot, drifting rings) following a tracked point."""
    base = beacon(bid, 0, 0, start=start, period=period, until=until, out=out, dot=dot, ring=ring, mode="ripple", reach=reach)

    def lay(sid, t0, fps):
        html, js = base(sid, t0, fps)
        gid = f"{sid}{bid}"
        html = html.replace(f'id="{gid}" style="left:0.0px;top:0.0px;', f'id="{gid}" style="left:0;top:0;will-change:transform;', 1)
        return html, js + [_follow(gid, track, t0, fps)]
    return lay


def tside_label(lid, track, text, side="left", start=1.0, out=None, gap=22):
    """A one-line tag beside a tracked point (gap px from it)."""
    def lay(sid, t0, fps):
        gid = f"{sid}{lid}"
        inner = side_label(lid + "i", 0, 0, text, side=side, start=0, out=None)(sid, t0, fps)[0]
        shift = -gap if side == "left" else gap
        html = (f'<div class="tlay" id="{gid}" style="opacity:0"><div style="position:absolute;left:{shift}px;top:0">{inner}</div></div>')
        js = [_follow(gid, track, t0, fps), f'tl.set("#{gid}i", {{opacity: 1}}, {t0:.4f});',
              f'tl.to("#{gid}", {{opacity: 1, duration: 0.4, ease: "power1.out"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
        return html, js
    return lay


# ---------------- clouds that sit on the ground of a moving plate (2026-12-19) ----------------
def ground_motion(pts_track, x0, y0, k=24, win=(2600, 1800), smooth=9):
    """Per frame (x, y, scale) of a spot that starts at screen (x0, y0) on frame 0 and moves with the ground under it.
    pts_track = per frame, a list of tracked ground points [x, y, v] (pins, route and zone points: the same points in
    every frame). Fits a similarity (move + scale + turn) to the k points nearest the spot among those near the frame
    (within win px of its centre) on both frame 0 and the frame in question; 2 points are enough, 1 gives a move only.
    The result is smoothed over `smooth` frames, so a point leaving the set gives no jump."""
    import numpy as np
    P0 = np.array([[p[0], p[1]] for p in pts_track[0]], float)
    near0 = (np.abs(P0[:, 0] - 960) < win[0]) & (np.abs(P0[:, 1] - 540) < win[1])
    d = np.hypot(P0[:, 0] - x0, P0[:, 1] - y0)
    out, last = [], (x0, y0, 1.0)
    for fr in pts_track:
        Q = np.array([[p[0], p[1]] for p in fr], float)
        ok = near0 & np.isfinite(Q).all(1) & (np.abs(Q[:, 0] - 960) < win[0]) & (np.abs(Q[:, 1] - 540) < win[1])
        idx = np.where(ok)[0]
        if len(idx) == 0:
            out.append(last); continue
        idx = idx[np.argsort(d[idx])][:k]
        A, B = P0[idx], Q[idx]
        if len(idx) == 1:
            last = (float(x0 + B[0, 0] - A[0, 0]), float(y0 + B[0, 1] - A[0, 1]), last[2]); out.append(last); continue
        ca, cb = A.mean(0), B.mean(0); a, b = A - ca, B - cb
        za, zb = a[:, 0] + 1j * a[:, 1], b[:, 0] + 1j * b[:, 1]
        m = (np.conj(za) @ zb) / max(1e-9, (np.conj(za) @ za).real)          # complex scale + turn
        z = complex(x0 - ca[0], y0 - ca[1]) * m
        last = (float(cb[0] + z.real), float(cb[1] + z.imag), float(abs(m))); out.append(last)
    if smooth > 1 and len(out) > smooth:
        arr = np.array(out); h = smooth // 2
        pad = np.concatenate([arr[:1].repeat(h, 0), arr, arr[-1:].repeat(h, 0)])
        ker = np.ones(smooth) / smooth
        arr = np.stack([np.convolve(pad[:, c], ker, "valid") for c in range(3)], 1)
        out = [tuple(map(float, r)) for r in arr]
    return out


def tcloud(cid, motion, img, shadow, w, h, sw, sh, shadow_off=(70, 110), drift=(3.0, -0.6), fade=1.2, start=0.0, out=None):
    """A cloud (and its soft shadow on the ground) riding on `motion` = per frame (x, y, scale) from ground_motion; it
    also drifts slowly with the wind (drift px a second at the first frame's scale). img/shadow = paths in the project;
    w, h / sw, sh = their pixel sizes (acv_clouds.layer writes them)."""
    def lay(sid, t0, fps):
        gid = f"{sid}{cid}"
        rows = []
        for k, (x, y, s) in enumerate(motion):
            t = k / fps
            rows.append(f"{x + drift[0] * t * s:.1f},{y + drift[1] * t * s:.1f},{s:.4f}")
        html = (f'<div class="cloudl" id="{gid}" style="opacity:0">'
                f'<img id="{gid}s" src="{shadow}" style="position:absolute;left:0;top:0;width:{sw}px;height:{sh}px;transform-origin:0 0;will-change:transform">'
                f'<img id="{gid}c" src="{img}" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;transform-origin:0 0;will-change:transform"></div>')
        js = [f"{{ const D = [{','.join(rows)}]; const c = document.getElementById('{gid}c'), s = document.getElementById('{gid}s'); "
              f"window.__acvT.push({{ t0: {t0:.4f}, n: D.length / 3, fps: {fps}, draw: (k) => {{ const x = D[3*k], y = D[3*k+1], q = D[3*k+2]; "
              f"c.style.transform = 'translate3d(' + (x - {w / 2:.1f} * q) + 'px,' + (y - {h / 2:.1f} * q) + 'px,0) scale(' + q + ')'; "
              f"s.style.transform = 'translate3d(' + (x + ({shadow_off[0]} - {sw / 2:.1f}) * q) + 'px,' + (y + ({shadow_off[1]} - {sh / 2:.1f}) * q) + 'px,0) scale(' + q + ')'; }} }}); }}",
              f'tl.to("#{gid}", {{opacity: 1, duration: {fade}, ease: "sine.inOut"}}, {t0 + start:.4f});'] + _out(f"#{gid}", out, t0)
        return html, js
    return lay


CSS += """
.cloudl { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; pointer-events: none; }
"""


# ---------------- FINAL card system (Veerappan CH10 final comps, 2026-12-20) ----------------
# Brief 5.4 (CH10 redo brief v2) + the film's one palette (user, 20 Dec 00:05: whites/greys, teal #397F78, orange
# #F4A340, neon red #FF3038 only for people's movements) + the user's notes on first cut v1 (19 Dec: "no box around
# dates", one box per card with the date and place inside it in a smaller font, fewer words) + 20 Dec 12:10 ("For all
# the maps titles, use a box card, so that the name is visible clearly... routes... need some glow, like a neon glow").
#   THREE colours (user, 20 Dec 15:10), the first changed to GOLD at 15:48 ("I dont like the red neon thing anymore... the
#   golden glow"): glossy gold with a soft glow (the date, the DAY counter, people's routes and their dots), whites and
#   greys (text, boxes), teal (zones, OUR READING). Place beacons keep their small red dot (18 Dec). No orange.
#   date line: the old font (Courier Prime Bold caps, 50 px) in glossy gold, NO box, top-left; DAY n / 108 the same, top-right
#   no source numbers on screen (user, 20 Dec 15:10: "Instead we will give clean source description")
#   map titles (labels, side labels, place names): one solid box card, tiny rounded corners
#   event card: ecard(), ONE box, the title, then a smaller date / place line; ecard(kind="reading") = OUR READING
#   versions: one line each inside one box (vcard), A and B white, C grey; source numbers in orange
#   people's routes: gold, a pale core + a soft amber halo; grey dashed routes for what no record backs
# Use: extra_css = R.CSS + R.theme_css("final"); cards with R.ecard / R.vcard.
FINAL_EXTRA = """
.dateback { background: radial-gradient(ellipse at 13% 14%, rgba(5,9,8,.50) 0%, rgba(5,9,8,.22) 40%, rgba(0,0,0,0) 66%); }
.neon { font-family: "Courier Prime"; font-weight: 700; font-size: 50px; line-height: 1; letter-spacing: .06em; text-transform: uppercase;
        left: 70px; top: 52px; padding: 0; border: 0; border-radius: 0; background: none; box-shadow: none; -webkit-text-stroke: 0;
        background: none; color: #FFD49A; -webkit-text-stroke: 1.3px #FFA238; filter: url(#acvGlowDate); }
/* golden glow (user, 20 Dec 15:48, with ChatGPT's night-drive frame: "I dont like the red neon thing anymore. Lets use the
   second one attached. the golden glow. For the fonts(only dates and day) and the route. Make it glossy so that it has the
   soft subtle glow to it"; 15:56, with the same frame: "it has a bit of golden orange. The fonts should have the same, inner
   white and golden orange glow. So goes for the route"): a white-hot core, a touch warmer at the bottom (gloss), in a
   golden-orange glow (hue ~37 deg, as sampled from that frame); 16:00 "Less white and more golden orange": the core now a
   warm gold (#FFEACB at the top to #FFAD4C at the bottom), the glow a deeper golden orange; 16:10 "When you make the outer
   glow, add some grain. The fonts have that gradient. Make them look more neon. So that those sharper font outline gets
   that glow": no gradient, a warm gold letter with a crisp golden-orange outline that lights a tight glow, and an outer
   glow with moving grain in it (SVG filters GLOW_DEFS below; acv_cards.build adds them and moves the grain); 16:15 "Reduce
   the feather of the glow, a bit less in size": the glows about 30 % tighter */
.tag .edge { inset: 0; border: 1.5px solid rgba(242,240,233,.42); background: rgba(17,25,23,.88); filter: none; border-radius: 4px;
             box-shadow: 0 3px 12px rgba(0,0,0,.38); }
.tag .t { color: #F2F0E9; }
.tag.small .t { font-family: "Special Elite"; font-size: 25px; padding: 7px 13px 5px; letter-spacing: .02em; }
.tag.days { left: auto; right: 72px; top: 62px; }
.tag.days .edge { display: none; }
.tag.days .t { font-family: "Courier Prime"; font-weight: 700; font-size: 30px; letter-spacing: .10em; padding: 0;
               background: none; color: #FFD49A; -webkit-text-stroke: 1.0px #FFA238; filter: url(#acvGlowDay); }
.grain { opacity: .10; }
.ecard { position: absolute; background: rgba(17,25,23,.90); border: 1.5px solid rgba(242,240,233,.42); border-radius: 4px;
         padding: 15px 22px 13px; box-shadow: 0 4px 18px rgba(0,0,0,.42); will-change: transform, opacity; }
.ecard .et { font-family: "Special Elite"; font-size: 36px; line-height: 1.15; color: #F2F0E9; letter-spacing: .01em; white-space: nowrap; }
.ecard .es { font-family: "Courier Prime"; font-weight: 700; font-size: 22px; letter-spacing: .09em; text-transform: uppercase;
             color: #A8AAA5; margin-top: 9px; white-space: nowrap; }
.fn, .ecard .fn { display: none; }   /* no source numbers on screen (user, 20 Dec 15:10): sources go in the description */
.ecard .ek { font-family: "Courier Prime"; font-weight: 700; font-size: 20px; letter-spacing: .18em; color: #6FC9BB; margin-bottom: 8px; }
.ecard.reading { border: 2px solid #6FC9BB; box-shadow: 0 0 12px rgba(111,201,187,.22), 0 4px 18px rgba(0,0,0,.42); }
.ecard .vl { font-family: "Special Elite"; font-size: 26px; line-height: 38px; color: #F2F0E9; white-space: nowrap; margin-top: 9px; }
.ecard .vl .lt { display: inline-block; font-family: "Courier Prime"; font-weight: 700; font-size: 22px; width: 30px; height: 30px;
                 line-height: 30px; text-align: center; border: 1.5px solid currentColor; border-radius: 4px; margin-right: 12px; position: relative; top: -2px; }
.ecard .vl.grey { color: #858984; }
/* place markers stay red in the final system (user, 20 Dec: gold is for dates, the day line and routes only) */
.mk::before { background: radial-gradient(circle at 50% 50%, #ffffff 0%, #fff3ec 20%, #ff9a80 40%, #ff3a26 64%, #d8160c 100%);
  box-shadow: 0 0 0 1px rgba(70,0,0,.30), 0 0 5px 2px rgba(255,50,32,.95), 0 0 14px 5px rgba(255,36,20,.48), 0 0 32px 10px rgba(255,30,18,.16); }
.mk::after { border: 2px solid rgba(255,58,38,.85); border-color: rgba(255,58,38,.85); box-shadow: 0 0 8px rgba(255,40,24,.6), inset 0 0 6px rgba(255,40,24,.35); }
.rline path { stroke: #FFD69A; stroke-width: 2.0; }
.rline { filter: url(#acvGlowLine); }
.rglow path { stroke: #FF982E; }
.rglow { filter: url(#acvGrain); }
.rline.grey path { stroke: #A8AAA5; stroke-width: 2.0; stroke-dasharray: 8 8; }
.rline.grey { filter: drop-shadow(0 0 2px rgba(0,0,0,.9)) drop-shadow(0 0 6px rgba(168,170,165,.35)); }
.vr { color: #F2F0E9; }
"""
THEMES["final"] = ((255, 150, 44), (57, 127, 120), FINAL_EXTRA)   # gold routes (20 Dec 15:48); place beacons stay red


def _glow_filter(fid, tight, kt, mid, wide, km, kw, region, inner="#FFB347", outer="#FF8A1E", shadow=True):
    """A neon glow with grain in its outer part (user, 20 Dec 16:10): the shape's own edge lights a tight glow (no grain);
    a wider golden-orange glow round it carries fine grain that moves every 2 frames (acv_cards.build changes the
    feTurbulence seed). kt, km, kw: gains for thin shapes (a 2 px route needs more than 50 px letters)."""
    sh = ('<feOffset in="SourceAlpha" dy="1" result="so"/><feGaussianBlur in="so" stdDeviation="1" result="sb"/>'
          '<feFlood flood-color="#000" flood-opacity=".55"/><feComposite in2="sb" operator="in" result="sh"/>') if shadow else ""
    shn = '<feMergeNode in="sh"/>' if shadow else ""
    return (f'<filter id="{fid}" {region} color-interpolation-filters="sRGB">'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="{tight}" result="t0"/>'
            f'<feComposite in="t0" in2="t0" operator="arithmetic" k2="{kt}" result="t"/>'
            f'<feFlood flood-color="{inner}"/><feComposite in2="t" operator="in" result="tg"/>'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="{mid}" result="m"/>'
            f'<feGaussianBlur in="SourceAlpha" stdDeviation="{wide}" result="w"/>'
            f'<feComposite in="m" in2="w" operator="arithmetic" k2="{km}" k3="{kw}" result="mw"/>'
            f'<feTurbulence id="{fid}N" type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="1" result="n"/>'
            f'<feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.0 0 0 0 -0.5" result="na"/>'
            f'<feComposite in="mw" in2="na" operator="arithmetic" k1="0.75" k2="0.42" result="mg"/>'
            f'<feFlood flood-color="{outer}"/><feComposite in2="mg" operator="in" result="og"/>'
            f'{sh}<feMerge>{shn}<feMergeNode in="og"/><feMergeNode in="tg"/>'
            f'<feMergeNode in="SourceGraphic"/></feMerge></filter>')


_TXT = 'x="-12%" y="-110%" width="124%" height="320%"'
_ALL = 'x="0" y="0" width="100%" height="100%"'
GLOW_DEFS = ('<svg width="0" height="0" style="position:absolute">'
             + _glow_filter("acvGlowDate", 0.9, 1.0, 2.5, 6.5, 1.35, 1.0, _TXT)
             + _glow_filter("acvGlowDay", 0.7, 1.0, 1.8, 4.8, 1.35, 1.0, 'x="-12%" y="-150%" width="124%" height="400%"')
             + _glow_filter("acvGlowLine", 0.9, 2.2, 2.1, 5.2, 4.0, 3.2, _ALL, shadow=False)
             + '<filter id="acvGrain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
               '<feTurbulence id="acvGrainN" type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="1" result="n"/>'
               '<feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  2.0 0 0 0 -0.5" result="na"/>'
               '<feComposite in="SourceGraphic" in2="na" operator="arithmetic" k1="0.75" k2="0.42"/></filter>'
             + '</svg>')



def _anchor(x, y, anchor):
    return f"right:{1920 - x}px;top:{y}px" if anchor == "right" else f"left:{x}px;top:{y}px"


def _card_in(gid, start, t0, parts=()):
    """Brief 5.4 motion: the box rises 10 px and fades in, then the title, then the date line (fades with a small
    settle; no typewriter effect)."""
    js = [f'tl.fromTo("#{gid}", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power2.out"}}, {t0 + start:.4f});']
    for sel, dt, dur in parts:
        js.append(f'tl.fromTo("#{gid} {sel}", {{opacity: 0, x: -6}}, {{opacity: 1, x: 0, duration: {dur}, ease: "power2.out"}}, {t0 + start + dt:.4f});')
    return js


def ecard(cid, x, y, title, sub="", fn=None, start=2.9, out=None, kind="", anchor="right"):
    """FINAL event card: ONE box, the title (36 px) and a smaller date / place line (22 px caps), an optional source
    number in orange. kind="reading": the OUR READING card (orange outline, the kicker on top, title = our reading).
    anchor="right": x is the box's right edge (cards sit top-right, clear of the date)."""
    def lay(sid, t0, fps):
        gid = f"{sid}{cid}"
        fnh = f'<span class="fn">{fn}</span>' if fn else ""
        kick = '<div class="ek">OUR READING</div>' if kind == "reading" else ""
        subh = f'<div class="es">{sub}</div>' if sub else ""
        html = (f'<div class="ecard{" reading" if kind == "reading" else ""}" id="{gid}" style="{_anchor(x, y, anchor)};opacity:0">'
                f'{kick}<div class="et">{title}{fnh}</div>{subh}</div>')
        parts = [(".et", 0.15, 0.35)] + ([(".es", 0.40, 0.30)] if sub else [])
        return html, _card_in(gid, start, t0, parts) + _out(f"#{gid}", out, t0)
    return lay


def vcard(cid, x, y, lines, start=2.9, out=None, anchor="right", head=None, step=0.2, at=None):
    """FINAL versions card: one box, one line per version (brief 5.4: they appear one by one, 200 ms apart, and leave
    together). lines = [(letter, text, fn, grey)], grey=True for a version no record backs (C). at = [seconds after
    start for each line] when each version should come in with its route. head: an optional small kicker."""
    def lay(sid, t0, fps):
        gid = f"{sid}{cid}"
        rows = ""
        for i, (lt, text, fn, grey) in enumerate(lines):
            fnh = f'<span class="fn">{fn}</span>' if fn else ""
            rows += f'<div class="vl{" grey" if grey else ""}" id="{gid}r{i}" style="opacity:0;height:0;margin-top:0;overflow:hidden"><span class="lt">{lt}</span>{text}{fnh}</div>'
        kh = f'<div class="ek">{head}</div>' if head else ""
        html = f'<div class="ecard" id="{gid}" style="{_anchor(x, y, anchor)};opacity:0">{kh}{rows}</div>'
        js = [f'tl.fromTo("#{gid}", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power2.out"}}, {t0 + start:.4f});']
        for i in range(len(lines)):
            dt = at[i] if at else 0.2 + i * step
            mt = 0 if (i == 0 and not head) else 9      # the box grows by one line as each version comes in
            js.append(f'tl.fromTo("#{gid}r{i}", {{opacity: 0, x: -6, height: 0, marginTop: 0}}, {{opacity: 1, x: 0, height: 38, marginTop: {mt}, '
                      f'duration: 0.35, ease: "power2.out"}}, {t0 + start + dt:.4f});')
        return html, js + _out(f"#{gid}", out, t0)
    return lay
