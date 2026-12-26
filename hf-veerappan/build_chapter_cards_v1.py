"""Veerappan, the chapter cards IV to XII (PC, 27 Dec 2026): the approved card of Chapter II (user, 23 Dec), number, thin line, title typed letter by letter, in the middle of the picture. See-through, 10 s: starts at 1 s, gone at 9.1 s; the edit cuts it to length and puts it on black or on a picture.
  python build_chapter_cards_v1.py      -> chapter-cards/<NN>-<name>/   ; render each: hyperframes render <dir> -o CHnn_S00_chapter-card_v1.mov --format mov"""
import os, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); LOOK = os.path.join(HERE, "..", "_kit", "look-v1"); OUT = os.path.join(HERE, "chapter-cards"); D = 10.0
CARDS = (("04", "IV", "THE PETITION"), ("05", "V", "THE NEW MOON"), ("06", "VI", "THE MOUSTACHE"), ("07", "VII", "THE MEDALLION"), ("08", "VIII", "THE VERDICT"), ("09", "IX", "THE MINISTER"), ("10", "X", "THE NORTHERN STAR"), ("11", "XI", "THE CATARACT"), ("12", "XII", "THE AMBULANCE"))
for no, num, T in CARDS:
    r = random.Random(int(no)); t, ts = 1.90, []
    for c in T: ts.append(round(t, 2)); t += r.uniform(.13, .20) + (.07 if c == " " else 0)      # an uneven hand, a short stop after a word
    o = os.path.join(OUT, no); os.makedirs(o, exist_ok=True); shutil.copytree(os.path.join(LOOK, "fonts"), os.path.join(o, "assets", "fonts"), dirs_exist_ok=True); [shutil.copy(os.path.join(LOOK, f), o) for f in ("package.json", "hyperframes.json")]; fonts = "\n".join(l for l in open(os.path.join(LOOK, "look_v1.css"), encoding="utf-8").read().splitlines() if l.startswith("@font-face"))
    open(os.path.join(o, "index.html"), "w", encoding="utf-8").write(f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><!-- Veerappan chapter card {num} (build_chapter_cards_v1.py) --><style>{fonts}
html, body {{ margin: 0; background: transparent; }} #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }} .layer {{ position: absolute; inset: 0; }}
.ch {{ position: absolute; left: 160px; width: 1600px; text-align: center; color: #F2F0E9; white-space: pre; text-shadow: 0 0 1px #071C1A, 0 3px 10px rgba(7,28,26,.85), 0 0 34px rgba(7,28,26,.55); }}
#num {{ top: 416px; font-family: "Courier Prime"; font-weight: 700; font-size: 46px; letter-spacing: .10em; opacity: 0; }} #rule {{ position: absolute; left: 916px; top: 490px; width: 88px; height: 2px; background: #D8D7D1; opacity: 0; box-shadow: 0 1px 6px rgba(7,28,26,.8); }}
#ttl {{ top: 516px; font-family: "Special Elite"; font-size: 104px; letter-spacing: .05em; }} #ttl span {{ opacity: 0; }}
</style></head><body><div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-duration="{D}" data-layout-allow-overlap><div id="s0" class="layer clip" data-start="0" data-duration="{D}" data-track-index="1"><div id="card" class="layer"><div class="ch" id="num">{num}</div><div id="rule"></div><div class="ch" id="ttl">{"".join(f'<span id="k{i}">{c}</span>' for i, c in enumerate(T))}</div></div></div></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
tl.to("#num", {{opacity: 1, duration: .6, ease: "power1.out"}}, 1.0); tl.to("#rule", {{opacity: .8, duration: .6, ease: "power1.out"}}, 1.3);
{ts}.forEach((t, i) => tl.set("#k" + i, {{opacity: 1}}, t));
tl.to("#card", {{opacity: 0, duration: 1.1, ease: "power1.in"}}, 8.0);
tl.set({{}}, {{}}, {D}); window.__timelines["main"] = tl;
</script></body></html>'''); print(no, num, T, "last letter at", ts[-1])
