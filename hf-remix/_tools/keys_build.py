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

HOOKS = FILM.parent / "hooks"   # one note per syllable, averaged over repeats (scripts/melody_syllables.py)
# phrase = hook file + the part of it to play (source times)
PHRASES = {
    "chura_liya":      dict(src="chura_liya", a=40.6, b=45.9),
    "chura_loop":      dict(src="chura_liya", a=40.6, b=42.7),
    "kaanta_laga":     dict(src="kaanta_laga", a=53.4, b=57.6),
    "mehbooba":        dict(src="mehbooba", a=41.1, b=44.9),
    "say_you_love_me": dict(src="say_you_love_me", a=4.1, b=6.9),
    "thoda_resham":    dict(src="thoda_resham", a=67.3, b=72.4),
    "yeh_mera_dil":    dict(src="yeh_mera_dil", a=31.0, b=36.9),
}
def phrase(name, vel=0.62):
    p = PHRASES[name]; ns = json.load(open(HOOKS / f"{p['src']}.json"))
    ns = [n[:] for n in ns if p["a"] <= n[0] < p["b"]]
    if not ns: return []
    t0 = ns[0][0]
    # legato like the voice: a note rings until the next one starts (small gaps closed), never past 1.6 s
    out = []
    for k, n in enumerate(ns):
        nxt = ns[k + 1][0] if k + 1 < len(ns) else n[0] + n[1]
        gap = nxt - (n[0] + n[1])
        d = min(1.6, (nxt - n[0] - 0.02) if gap < 0.2 else n[1])
        out.append([round(n[0] - t0, 3), round(max(0.1, d), 3), int(n[2]), vel])
    return out
def at(t0, notes, vel=None): return [[round(t0 + n[0], 3), n[1], n[2], vel if vel is not None else n[3]] for n in notes]
def key(t, year, dur=0.5, vel=0.5): return [[t, dur, year_midi(year), vel]]

def back(t, year): return [[t, 0.7, year_midi(year), 0.33, "R"]]   # held year key landing again after a phrase (soft)
def phrase_end(t0, name): ph = phrase(name); return round(t0 + ph[-1][0] + ph[-1][1] + 0.3, 3)

def loop(name, t0, t1, fade=True):
    ph = phrase(name); L = ph[-1][0] + ph[-1][1] + 0.12; out = []; k = 0
    while t0 + k * L < t1:
        v = 0.62 * (1 - 0.55 * (k * L) / max(0.1, t1 - t0)) if fade else 0.62
        out += at(t0 + k * L, ph, v); k += 1
    return [n for n in out if n[0] < t1]

# Melody phrases parked (user, 2026-12-17: "Its completely off, lets skip this step"). Only the year keys sound when they go down.
SHOTS = {
    "ch01-s00-card": [],
    "ch01-s01-birmingham": [],
    "ch01-s02-flashback": key(0.9, 1994),
    "ch01-s03-shop": key(6.0, 2002),
    "ch01-s04-borrowed": [],
    "ch01-s05-back": key(2.4, 2002) + key(15.4, 2005),
    "ch01-s06-circles": [],
    "ch03-s00-card": key(3.6, 2019),
    "ch03-s01-exposure": [],
    "ch03-s02-nostalgia": [],
    "ch03-s03-reels": key(0.8, 2020),
    "ch03-s04-young": key(1.2, 2022),
}
DUR = {"ch01-s00-card": 6, "ch01-s01-birmingham": 15, "ch01-s02-flashback": 24, "ch01-s03-shop": 36, "ch01-s04-borrowed": 15, "ch01-s05-back": 22, "ch01-s06-circles": 17, "ch03-s00-card": 6, "ch03-s01-exposure": 25, "ch03-s02-nostalgia": 30, "ch03-s03-reels": 12, "ch03-s04-young": 23}

only = sys.argv[1:]
js = {s: [[n[0], n[1], n[2]] + ([1] if len(n) > 4 else []) for n in v] for s, v in SHOTS.items()}
(HERE / "_kit/data/keynotes.js").write_text("window.KEYNOTES=" + json.dumps(js, separators=(",", ":")) + ";\n")
py = ["uv", "run", "--quiet", "--python", "3.11", "--with", "numpy<2", "--with", "soundfile", "--with", "scipy", "python", "-I", str(Path.home() / "Documents/ACV-CLAUDE-Tools/scripts/piano_render.py")]
for s, v in SHOTS.items():
    if only and s not in only: continue
    nf = AUD / f"{s}_keys.json"; nf.write_text(json.dumps(v))
    subprocess.run(py + [str(nf), str(AUD / f"{s}_keys.wav"), "--len", str(DUR[s])], check=True)
print("keynotes.js written:", {s: len(v) for s, v in SHOTS.items()})
