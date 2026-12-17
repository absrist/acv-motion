#!/usr/bin/env python3
"""Piano keys with sound (user rule, 2026-12-17): every key pressed on screen plays its note.
- A year key going down plays that key's own note.
- When a song is on screen, a short phrase of its melody plays on the keys (traced from the vocal,
  played on a CC0 piano, never the original recording).
Writes _kit/data/keynotes.js (window.KEYNOTES[shot] = [[t, dur, midi], ...]) for the on-screen keys,
and _audio/<shot>_keys.wav for the sound. Keyboard: 33 white keys, key 0 = C3 (MIDI 48), key i = year 1994 + i."""
import json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FILM = Path.home() / "ACViO/Why Every Bollywood Hit Is Now a Remix/01 Research/Melody refs/notes"
AUD = HERE / "_audio"; AUD.mkdir(exist_ok=True)
WHITE = [0, 2, 4, 5, 7, 9, 11]
def year_midi(y):
    i = y - 1994; return 48 + 12 * (i // 7) + WHITE[i % 7]

# phrase = song file, window in the source, optional first-note cap
PHRASES = {
    "chura_liya":      dict(src="chura_liya", a=40.66, b=45.4),
    "chura_loop":      dict(src="chura_liya", a=40.66, b=42.2),
    "kaanta_laga":     dict(src="kaanta_laga", a=47.10, b=51.0),
    "mehbooba":        dict(src="mehbooba", a=48.80, b=51.4),
    "say_you_love_me": dict(src="say_you_love_me", a=4.10, b=8.0),
    "thoda_resham":    dict(src="thoda_resham", a=4.10, b=10.2, cap_first=1.0),
    "yeh_mera_dil":    dict(src="yeh_mera_dil", a=24.70, b=29.5),
}
def phrase(name, vel=0.62):
    p = PHRASES[name]; ns = json.load(open(FILM / f"{p['src']}.json"))["notes"]
    ns = [n[:] for n in ns if p["a"] <= n[0] < p["b"] and n[1] >= 0.1 and 50 <= n[2] <= 84]
    if not ns: return []
    if p.get("cap_first") and ns[0][1] > p["cap_first"]:
        cut = ns[0][1] - p["cap_first"]; ns[0][1] = p["cap_first"]
        for n in ns[1:]: n[0] -= cut
    t0 = ns[0][0]; out = []
    for k, n in enumerate(ns):
        nxt = ns[k + 1][0] if k + 1 < len(ns) else n[0] + n[1]
        d = min(1.2, max(n[1], nxt - n[0] - 0.02) if nxt - (n[0] + n[1]) < 0.15 else n[1])
        out.append([round(n[0] - t0, 3), round(d, 3), int(n[2]), vel])
    return out
def at(t0, notes, vel=None): return [[round(t0 + n[0], 3), n[1], n[2], vel if vel is not None else n[3]] for n in notes]
def key(t, year, dur=0.9, vel=0.5): return [[t, dur, year_midi(year), vel]]

def loop(name, t0, t1, fade=True):
    ph = phrase(name); L = ph[-1][0] + ph[-1][1] + 0.12; out = []; k = 0
    while t0 + k * L < t1:
        v = 0.62 * (1 - 0.55 * (k * L) / max(0.1, t1 - t0)) if fade else 0.62
        out += at(t0 + k * L, ph, v); k += 1
    return [n for n in out if n[0] < t1]

SHOTS = {
    "ch01-s00-card": [],
    "ch01-s01-birmingham": [],
    "ch01-s02-flashback": key(0.9, 1994) + at(10.7, phrase("chura_liya")),
    "ch01-s03-shop": key(6.0, 2002) + at(17.3, phrase("kaanta_laga")),
    "ch01-s04-borrowed": at(7.6, phrase("mehbooba")) + at(10.6, phrase("say_you_love_me", 0.55)),
    "ch01-s05-back": at(2.9, phrase("thoda_resham")) + key(2.4, 2002) + key(15.4, 2005) + at(16.0, phrase("yeh_mera_dil")),
    "ch01-s06-circles": loop("chura_loop", 11.2, 16.6),
}
DUR = {"ch01-s00-card": 6, "ch01-s01-birmingham": 15, "ch01-s02-flashback": 24, "ch01-s03-shop": 36, "ch01-s04-borrowed": 15, "ch01-s05-back": 22, "ch01-s06-circles": 17}

only = sys.argv[1:]
js = {s: [[n[0], n[1], n[2]] for n in v] for s, v in SHOTS.items()}
(HERE / "_kit/data/keynotes.js").write_text("window.KEYNOTES=" + json.dumps(js, separators=(",", ":")) + ";\n")
py = ["uv", "run", "--quiet", "--python", "3.11", "--with", "numpy<2", "--with", "soundfile", "--with", "scipy", "python", "-I", str(Path.home() / "Documents/ACV-CLAUDE-Tools/scripts/piano_render.py")]
for s, v in SHOTS.items():
    if only and s not in only: continue
    nf = AUD / f"{s}_keys.json"; nf.write_text(json.dumps(v))
    subprocess.run(py + [str(nf), str(AUD / f"{s}_keys.wav"), "--len", str(DUR[s])], check=True)
print("keynotes.js written:", {s: len(v) for s, v in SHOTS.items()})
