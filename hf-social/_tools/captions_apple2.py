"""Apple-style captions v2 for ACVIO reels (2026-12-17, user: "the VO text is flickering a bit" + "make the glass a bit less glossy").

Why v1 flickered: every caption line was its own glass pill that faded out, left an empty frame, and popped back in every
1-2 s; the liquid displacement filter on the glass also shimmered over moving footage.

v2: one glass pill per spoken BLOCK (lines with no pause longer than BLOCK_GAP between them). The pill holds still while
the lines change inside it (all lines of a block share one grid cell, so the pill is as wide as its widest line and never
resizes); it only comes and goes at real pauses. Words still fill dim -> white as they are spoken.
Glass: frosted and matte (stronger blur, little saturation, faint rim, no top sheen, no displacement).

Use: import captions_apple2; nk.glass_captions = lambda: captions_apple2.html_for(nk.CFG, nk.b, top=1160)
"""
import html, json, pathlib

W, H = 1080, 1920
BLOCK_GAP = 0.9
MAX_CHARS = 28   # 2026-12-17: longer lines ran past the glass pill ("the text comes out the glass background")


def split_long(groups, max_chars=MAX_CHARS):
    """Split any caption line longer than max_chars into two lines at the word break nearest the middle."""
    out = []
    for g in groups:
        ws, ends = g[0], g[1]
        text = " ".join(w for w, *_ in ws)
        if len(text) <= max_chars or len(ws) < 2:
            out.append(g)
            continue
        best, bk = None, 1
        for k in range(1, len(ws)):
            a = len(" ".join(w for w, *_ in ws[:k])); b2 = len(" ".join(w for w, *_ in ws[k:]))
            sc = max(a, b2)
            if best is None or sc < best:
                best, bk = sc, k
        for part_ws, part_ends in ((ws[:bk], ends[:bk]), (ws[bk:], ends[bk:])):
            out.extend(split_long([(part_ws, part_ends, part_ws[0][1], part_ends[-1]) + tuple(g[4:])], max_chars))
    return out


def blocks_of(groups):
    out = []
    for g in groups:
        ws = g[0]
        if out and ws[0][1] - out[-1][-1][0][-1][2] <= BLOCK_GAP:
            out[-1].append(g)
        else:
            out.append([g])
    return out


def html_for(cfg, b, top=1160, size=44, nudges=None):
    nudges = nudges or {}
    b.WORDS[cfg["vo"]] = json.loads(pathlib.Path(cfg["words_json"]).read_text())[cfg["vo"]]
    groups = split_long(b.caption_groups(cfg))
    blocks = blocks_of(groups)
    rows, js_lines = [], []
    gi = 0
    for bi, blk in enumerate(blocks):
        bstart = 0.0 if bi == 0 else max(0.0, round(blk[0][0][0][1] - 0.18, 2))
        last_end = blk[-1][0][-1][2]
        nxt = blocks[bi + 1][0][0][0][1] - 0.18 if bi + 1 < len(blocks) else cfg["dur"]
        bend = round(min(last_end + 0.6, nxt - 0.06), 2)
        lines = []
        for k, (ws, ends, _s, _e) in enumerate(blk):
            spans = []
            for j, ((w, t, _), e) in enumerate(zip(ws, ends)):
                nx = ws[j + 1][1] if j + 1 < len(ws) else e
                fill = max(0.12, min(0.55, nx - t))
                spans.append(f'<span class="cw" data-t="{t:.2f}" data-f="{fill:.2f}">{html.escape(w)}</span>')
            ls = bstart if k == 0 else round(ws[0][1] - 0.1, 2)
            le = bend if k == len(blk) - 1 else round(blk[k + 1][0][0][1] - 0.1, 2)
            txt = " ".join(w for w, *_ in ws)
            dx = nudges.get(txt, 0)
            sty = f' style="left:{dx}px"' if dx else ""
            lines.append(f'<div id="cap-l{gi}" class="capline"{sty} data-text="{html.escape(txt)}" data-ls="{ls}" data-le="{le}" data-first="{1 if k == 0 else 0}" data-last="{1 if k == len(blk) - 1 else 0}">{" ".join(spans)}</div>')
            gi += 1
        rows.append(f'    <div id="cap-b{bi}" class="clip capblock" data-start="{bstart}" data-duration="{round(bend - bstart, 2)}" data-track-index="0">'
                    f'<div class="lg">{"".join(lines)}</div></div>')
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capblock {{ position: absolute; left: 40px; width: 1000px; top: {top}px; height: 160px; display: flex; align-items: flex-start; justify-content: center; overflow: visible; }}
    .lg {{ position: relative; display: grid; max-width: 1000px; padding: 15px 36px 13px; border-radius: 999px; isolation: isolate;
      background: linear-gradient(180deg, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0.04) 100%), rgba(18,20,24,0.34);
      backdrop-filter: blur(18px) saturate(120%); -webkit-backdrop-filter: blur(18px) saturate(120%);
      box-shadow: 0 12px 34px rgba(0,0,0,0.26), inset 0 0 0 1px rgba(255,255,255,0.10); }}
    .lg::before {{ content: ""; position: absolute; inset: 0; border-radius: inherit; padding: 1px; pointer-events: none;
      background: linear-gradient(180deg, rgba(255,255,255,0.32) 0%, rgba(255,255,255,0.08) 50%, rgba(255,255,255,0.16) 100%);
      -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; }}
    .capline {{ grid-area: 1 / 1; justify-self: center; position: relative; z-index: 1; text-align: center; white-space: nowrap;
      font-family: "Inter", sans-serif; font-weight: 700; font-size: {size}px; line-height: 1.32; letter-spacing: -0.012em; opacity: 0; }}
    .cw {{ display: inline-block; padding: 0 5px; color: transparent; -webkit-background-clip: text; background-clip: text;
      background-image: linear-gradient(90deg, #ffffff 0%, #ffffff 46%, rgba(255,255,255,0.45) 54%, rgba(255,255,255,0.45) 100%);
      background-size: 220% 100%; background-position: 100% 0; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(rows)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .capblock").forEach((bk) => {{
      const s = parseFloat(bk.dataset.start), end = s + parseFloat(bk.dataset.duration);
      const lg = bk.querySelector(".lg");
      if (s === 0) tl.set(lg, {{ opacity: 1, y: 0, scale: 1 }}, 0);
      else tl.fromTo(lg, {{ opacity: 0, y: 10, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "power3.out" }}, s);
      tl.to(lg, {{ opacity: 0, y: -6, duration: 0.2, ease: "power2.in" }}, end - 0.2);
      bk.querySelectorAll(".capline").forEach((ln) => {{
        const ls = parseFloat(ln.dataset.ls), le = parseFloat(ln.dataset.le);
        if (ln.dataset.first === "1") tl.set(ln, {{ opacity: 1 }}, ls);
        else tl.fromTo(ln, {{ opacity: 0, y: 6 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power2.out" }}, ls);
        if (ln.dataset.last !== "1") tl.to(ln, {{ opacity: 0, y: -4, duration: 0.12, ease: "power1.in" }}, le - 0.12);
        ln.querySelectorAll(".cw").forEach((w) => {{
          const t = parseFloat(w.dataset.t), f = parseFloat(w.dataset.f);
          tl.fromTo(w, {{ backgroundPosition: "100% 0%" }}, {{ backgroundPosition: "0% 0%", duration: f, ease: "none" }}, Math.max(ls, t - 0.03));
        }});
      }});
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


NUDGES_DIR = pathlib.Path(__file__).parent / "caption_nudges"


def load_nudges(reel_name):
    """Per-line horizontal corrections (px) measured by caption_centre.py, so each line's ink sits exactly on x 540."""
    f = NUDGES_DIR / f"{reel_name}.json"
    return json.loads(f.read_text()) if f.exists() else {}
