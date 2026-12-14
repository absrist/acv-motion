"""Writes compositions/captions.html for the Eleven Days reel.

Word times are seconds in the source (film timeline for narration, hearing
video for the senate clips), measured with faster-whisper and silencedetect.
Each segment maps source time to reel time with `shift`.
Run: python -I tools/make_captions.py  (from the project folder)
"""
import html, pathlib

# (shift = reel_time - source_time, groups[ [ (word, t), ... ], end ])
SEGMENTS = [
    # Hearing: Kennedy (ts 5905.30 -> reel 0.0)
    (-5905.30, [
        ([("I", 5905.54), ("don't", 5905.98), ("mean", 5906.10), ("any", 5906.26), ("disrespect,", 5906.46)], 5907.20),
        ([("but", 5907.32), ("do", 5907.40), ("you", 5907.78), ("think", 5907.88)], 5908.05),
        ([("Elvis", 5908.10), ("is", 5908.40), ("still", 5908.66), ("alive?", 5908.84)], 5909.90),
    ]),
    # VO who (film 31.45 -> reel 10.10)
    (10.10 - 31.45, [
        ([("The", 31.83), ("man", 31.91), ("at", 32.11), ("the", 32.31), ("witness", 32.41), ("table", 32.63)], 32.95),
        ([("runs", 33.01), ("the", 33.47), ("company", 33.65)], 33.85),
        ([("that", 33.89), ("makes", 34.17), ("the", 34.41), ("chips", 34.59)], 34.80),
        ([("behind", 34.85), ("almost", 35.77), ("every", 36.19)], 36.60),
        ([("AI", 36.67), ("system", 36.93), ("on", 37.31), ("Earth.", 37.69)], 38.40),
    ]),
    # VO alice (film 67.55 -> reel 18.40)
    (18.40 - 67.55, [
        ([("A", 67.87), ("woman", 67.97), ("he", 68.15), ("has", 68.41), ("admitted", 68.59)], 68.85),
        ([("to", 68.87), ("having", 69.11), ("an", 69.37), ("affair", 69.55), ("with.", 69.71)], 70.50),
        ([("And", 70.59), ("a", 70.71), ("woman", 70.81), ("who,", 70.99)], 71.30),
        ([("according", 71.35), ("to", 71.59), ("The", 71.70), ("New", 71.81), ("York", 71.95), ("Times,", 72.07)], 73.00),
        ([("American", 73.11), ("officials", 73.33), ("had", 73.67), ("concluded", 74.33)], 74.75),
        ([("was", 74.83), ("working", 75.39), ("for", 75.65), ("Chinese", 75.89), ("intelligence.", 76.15)], 77.20),
    ]),
    # VO resign (film 774.70 -> reel 28.20)
    (28.20 - 774.70, [
        ([("November", 775.06), ("12th.", 775.32)], 776.25),
        ([("Jensen", 776.40), ("Huang", 776.52), ("resigns", 776.82)], 777.30),
        ([("as", 777.38), ("president,", 777.60), ("chief", 778.58), ("executive", 778.66)], 779.00),
        ([("and", 779.04), ("director", 779.42), ("of", 779.68), ("the", 779.88), ("company", 780.02)], 780.25),
        ([("he", 780.30), ("founded", 780.54), ("33", 780.88), ("years", 781.76), ("earlier.", 782.46)], 783.40),
    ]),
    # VO day 8 (film 805.25 -> reel 37.20)
    (37.20 - 805.25, [
        ([("Day", 805.61), ("eight.", 805.81)], 807.00),
        ([("Nvidia's", 807.17), ("stock", 807.79), ("falls", 808.25), ("nearly", 809.07), ("14%", 809.43)], 810.10),
        ([("in", 810.19), ("a", 810.49), ("single", 810.59), ("session.", 810.77)], 811.70),
    ]),
    # VO trump (film 829.65 -> reel 43.40)
    (43.40 - 829.65, [
        ([("President", 830.01), ("Trump", 830.29), ("says,", 830.79)], 831.10),
        ([("again", 831.15), ("and", 831.75), ("again,", 832.05)], 832.50),
        ([("that", 832.55), ("he", 833.11), ("wants", 833.29), ("Huang", 833.57), ("back.", 833.87)], 834.75),
    ]),
    # VO day 10 / 11 (film 851.05 -> reel 48.20)
    (48.20 - 851.05, [
        ([("Day", 851.45), ("ten.", 851.65)], 852.15),
        ([("The", 852.21), ("board", 852.25), ("changes", 852.43), ("its", 852.75), ("mind.", 853.01)], 854.45),
        ([("Day", 854.62), ("eleven.", 854.85)], 855.65),
        ([("November", 855.74), ("23rd.", 856.25)], 857.20),
        ([("Nvidia's", 857.30), ("board", 857.79), ("votes", 858.07), ("unanimously", 858.61)], 859.75),
        ([("to", 859.85), ("reinstate", 859.95), ("Jensen", 860.61), ("Huang.", 861.27)], 862.20),
    ]),
    # VO up (film 874.40 -> reel 59.10)
    (59.10 - 874.40, [
        ([("Nvidia's", 874.74), ("stock", 875.00), ("rises", 875.38), ("31.5%.", 875.76)], 877.55),
        ([("Its", 877.70), ("best", 878.18), ("day", 878.56)], 879.20),
        ([("since", 879.28), ("2003.", 879.86)], 881.20),
    ]),
    # Hearing: Huang / Kennedy (ts 5979.30 -> reel 65.90)
    (65.90 - 5979.30, [
        ([("I", 5979.45), ("needed", 5979.50), ("to", 5979.74), ("be", 5979.96), ("more", 5980.10), ("careful.", 5980.32)], 5981.40),
        ([("You", 5982.46), ("think?", 5982.70)], 5983.90),
        ([("What", 5984.08), ("was", 5984.32), ("the", 5984.48), ("first", 5984.64), ("clue,", 5984.90)], 5985.20),
        ([("Sherlock?", 5985.28)], 5986.15),
    ]),
]

groups = []
for shift, gs in SEGMENTS:
    for words, end in gs:
        ws = [(w, round(t + shift, 2)) for w, t in words]
        g_end = round(end + shift, 2)
        ends = [ws[i + 1][1] for i in range(len(ws) - 1)] + [min(g_end, ws[-1][1] + 0.7)]
        groups.append((ws, ends, g_end))

lines = []
for gi, (ws, ends, g_end) in enumerate(groups):
    start = max(0.0, round(ws[0][1] - 0.12, 2))
    if gi == 0:
        start = 0.0  # frame 0 is the hook: first line already on screen
    dur = round(g_end - start, 2)
    spans = " ".join(
        f'<span class="cw" data-t="{t}" data-e="{e:.2f}">{html.escape(w)}</span>'
        for (w, t), e in zip(ws, ends)
    )
    lines.append(
        f'    <div id="cap-g{gi}" class="clip capgroup" data-start="{start}" data-duration="{dur}" '
        f'data-track-index="0"><div class="capline">{spans}</div></div>'
    )

page = f"""<template>
  <style>
    @font-face {{ font-family: "IBM Plex Sans"; src: url("assets/fonts/IBMPlexSans-latin-var.woff2") format("woff2"); font-weight: 100 700; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .capgroup {{ position: absolute; left: 120px; width: 768px; top: 1096px; height: 150px; display: flex; align-items: flex-start; justify-content: center; overflow: visible; }}
    .capline {{ width: 768px; text-align: center; font-family: "IBM Plex Sans", sans-serif; font-weight: 600; font-size: 50px; line-height: 1.32; letter-spacing: -0.01em; color: #f3ede2; }}
    .cw {{ display: inline-block; padding: 0 6px; margin: 0 -2px; border-radius: 4px; opacity: 0.38; background: rgba(196, 64, 50, 0); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(lines)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll("#root .capgroup").forEach((g) => {{
      const s = parseFloat(g.dataset.start), d = parseFloat(g.dataset.duration), end = s + d;
      tl.fromTo(g, {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: s === 0 ? 0.01 : 0.18, ease: "power2.out" }}, s);
      g.querySelectorAll(".cw").forEach((w) => {{
        const t = parseFloat(w.dataset.t), e = parseFloat(w.dataset.e);
        tl.to(w, {{ opacity: 1, backgroundColor: "rgba(196, 64, 50, 1)", duration: 0.08, ease: "none" }}, t);
        tl.to(w, {{ backgroundColor: "rgba(196, 64, 50, 0)", duration: 0.1, ease: "none" }}, Math.max(t + 0.1, e - 0.02));
      }});
      tl.to(g, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, end - 0.12);
      tl.set(g, {{ opacity: 0, visibility: "hidden" }}, end);
    }});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
out = pathlib.Path(__file__).resolve().parent.parent / "compositions" / "captions.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print(f"wrote {out} with {len(groups)} groups")
