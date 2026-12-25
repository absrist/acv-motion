"""Chapter III's first sound kit laid under the timing draft v2, each sound at its picture (Mac, 25 Dec 2026, PC's job 1 of 17:23). No voice, no music. The picture is copied, not encoded again.
  python -I sounds_ch03_draft_v1.py <draft in.mp4> <out.mp4> <list.md>
Beds about -31 LUFS, single sounds a bit above them, the bolt the loudest; nothing above -6 dB peak."""
import os, subprocess, sys, tempfile, wave, numpy as np
IN, OUT, LIST = sys.argv[1:4]; SR = 48000; D = os.path.expanduser("~/ACViO/Veerappan - The Man The Forest Hid/07 SFX/Generated/Chapter III - The Jail v1/CH03_")
LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", IN], capture_output=True, text=True).stdout); N = round(LEN * SR); MIX = np.zeros((N, 2), np.float64); ROWS = []
load = lambda n: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", D + n + ".wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def low(x, hz):                                                                 # soft low-pass: further away, or behind a door
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x, axis=0) / np.sqrt(1 + (f / hz) ** 4)[:, None], len(x), axis=0)
def room(x, secs, wet, hz=3500, seed=3):                                                # a plain echo: noise that dies away
    n = int(secs * SR); ir = np.random.default_rng(seed).normal(size=(n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]; ir[:int(.012 * SR)] = 0; ir = low(ir, hz); ir /= np.sqrt((ir ** 2).sum(0)); L = len(x) + n; w = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0); w[:len(x)] += x * (1 - wet) / wet; return w * wet
rms = lambda x: np.sqrt(np.convolve((x ** 2).mean(1), np.ones(4800) / 4800, "valid").max())          # the loudest 0.1 s
db = lambda v: 10 ** (v / 20); ts = lambda t: f"{int(t + .05) // 60}:{(t + .05) % 60:04.1f}"
def put(x, t):
    i = round(t * SR); n = min(len(x), N - i); MIX[i:i + n] += x[:n]
def bed(name, a, b, gain, fi, fo, what):
    x = load(name); n = round((b - a) * SR); x = np.tile(x, (n // len(x) + 1, 1))[:n] * db(gain + 4); t = np.arange(n) / SR; x *= np.minimum(np.clip(t / fi, 0, 1), np.clip((b - a - t) / fo, 0, 1))[:, None] ** 1.5; put(x, a); ROWS.append((a, b, what, name, 20 * np.log10(np.sqrt((x ** 2).mean()))))
def one(name, t, level, what, onset=0.0, cut=None, fi=0.0, hz=None, echo=None, away=0.0):
    """t = the moment you hear it; level = its loudest 0.1 s in dB"""
    x = load(name)
    if cut: x = x[:round(cut * SR)]; x[-240:] *= np.linspace(1, 0, 240)[:, None]
    if fi: n = round(fi * SR); x[:n] *= (np.linspace(0, 1, n) ** 2)[:, None]
    if away: x *= db(-away * np.arange(len(x)) / len(x))[:, None]
    if hz: x = low(x, hz)
    if echo: x = room(x, *echo)
    x *= db(level + (0 if "bolt" in name else 2)) / rms(x); p = np.abs(x).max(); x *= min(1, db(-8.5) / p); put(x, t - onset); ROWS.append((t, None, what, name, 20 * np.log10(rms(x))))
# ---------------------------------------------------------------- the night of 19 May 1992
bed("S02_crickets_far_loop", 23.3, 46.3, 1, 1.6, .9, "Night crickets, the verandah")
one("S02_steps_dry_ground", 34.6, -33, "Steps on dry ground, very low, as the men come in from the dark", hz=3200, fi=.5)
one("S02_lantern_out", 41.05, -30, "A breath, the lantern goes out", onset=.35)
# ---------------------------------------------------------------- the forest road
one("S04_bus_engine", 75.9, -23, "The bus comes nearer", cut=9.0, fi=4.5)
ROWS.append((84.9, None, "**The engine stops dead.** Nothing for half a second, then the dust", "", None))
one("S04_stones_settle", 85.5, -33, "Small stones and dust settle", hz=5000, away=8)
bed("S02_crickets_far_loop", 106.6, 142.4, -5, 2.0, 1.2, "Night crickets again, lower, the villages map")
one("S05_dog_1", 123.7, -34, "A dog, far away, once", onset=.08, hz=2200, echo=(1.2, .35, 2000)); one("S05_dog_2", 124.35, -36, "", onset=.07, hz=2200, echo=(1.2, .35, 2000))
bed("S06_wind_hills_loop", 154.6, 183.4, 5, 2.0, 1.5, "Wind, M.M. Hills")
# ---------------------------------------------------------------- the lights
one("S07d_light_on_1", 226.15, -31, "1 dry switch: the first of the 36 lights turns amber", onset=.02)
# ---------------------------------------------------------------- the jail wall
bed("S08_wind_open_loop", 253.5, 264.0, 5, 1.2, 1.0, "Wind, the jail wall in the evening")
one("S08_crow_1", 255.6, -31, "A crow", onset=.09, hz=5000); one("S08_crow_2", 258.0, -34, "A 2nd crow, further off", onset=.03, hz=3500); one("S08_crow_4", 260.7, -32, "The crow again", onset=.08, hz=5000)
bed("S08_rain_ground_loop", 282.2, 292.9, -2, 1.0, 1.4, "Rain, 1996"); bed("S08_wind_open_loop", 291.9, 300.2, 5, 1.2, 1.2, "Dry wind, 1997 and 1998"); one("S08_crow_3", 296.4, -34, "A crow", onset=.01, hz=4000); bed("S08_rain_ground_loop", 299.0, 308.05, -2, 1.2, .25, "Rain again, 1999")
# ---------------------------------------------------------------- the door, the lights, the calendars
one("S09_iron_bolt", 308.15, -21, "**The iron bolt, the jail's door.** The chapter's own sound", onset=.07, echo=(1.6, .22, 2500))
one("S07d_light_on_2", 339.05, -31, "1 dry switch: the first of the 4 lights turns amber", onset=.02)
one("S11_calendar_page_1", 346.85, -31, "A page, on the calendar. The picture has no page turning, the light moves on by days: say so if it feels wrong"); one("S11_calendar_page_2", 370.05, -31, "A calendar page", onset=.06); one("S11_calendar_page_3", 417.35, -31, "A calendar page", onset=.09); one("S11_calendar_page_1", 475.05, -32, "A calendar page")
# ---------------------------------------------------------------- the court, the door again, the corridor
bed("S13_morning_birds_loop", 397.7, 417.2, 1, 1.6, 1.0, "Morning birds, the court in Mysuru"); one("S13_bicycle_bell", 404.0, -32, "A bicycle bell, down the street", onset=.04, hz=5000, echo=(.8, .2, 3000))
one("S09_keys", 425.3, -29, "Keys, the door again", echo=(1.2, .2, 2500)); one("S09_key_turns", 435.1, -30, "**My guess:** a key turns after \"so can Rajkumar\". The door stays shut, so say so if it promises too much", onset=.02, echo=(1.2, .2, 2500))
one("S14_steps_corridor", 437.2, -30, "Steps going away down the corridor", hz=3800, echo=(1.8, .38, 2600), away=11)
one("S14_typewriter_far", 446.2, -35, "A typewriter behind a door", hz=1500, echo=(1.4, .35, 1500))
one("S09_iron_bolt", 495.35, -21, "**The iron bolt again,** the chapter's last sound", onset=.07, echo=(2.2, .28, 2500))
ROWS += [(14.2, None, "_No sound yet: the tape rewinding (not in this kit), also at 5:44_", "", None), (209.0, 218.2, "_Silent on purpose: the 9 seconds of black_", "", None), (358.8, 369.8, "_No sound yet: Bengaluru at night (not in this kit)_", "", None), (438.0, 459.0, "_The ceiling fan is missing on purpose, so the corridor is silent under the steps and the typewriter_", "", None), (487.0, 495.0, "_Silent: the date alone on black_", "", None)]
pk = 20 * np.log10(np.abs(MIX).max()); assert pk < -6.3, pk
w = tempfile.mktemp(".wav"); q = np.round(MIX * 8388607).astype("<i4").reshape(-1); f = wave.open(w, "wb"); f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR); f.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()); f.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True); os.remove(w)
o = ["# Chapter III - The Jail - the sounds in the draft, v1", "", "_Made by `sounds_ch03_draft_v1.py` on the Mac, 25 December 2026, for `10 Exports/Review Drafts/CH03_timing_draft_v2_with-sounds_v1.mp4`. No voice, no music. Listen with headphones, then say for example \"3:46, too loud\" or \"4:15, no crows\"._", "", "| Time | What you hear |", "|---|---|"]
for a, b, what, name, lv in sorted(ROWS, key=lambda r: r[0]):
    if what: o.append(f"| {ts(a)[:-2] if not b else ts(a)[:-2] + ' to ' + ts(b)[:-2]} | {what} |")
o += ["", "**Not used:** the switches 3 and 4, and the dog 3. They're other takes of the same sounds.", "**Levels:** the beds are low, the single sounds a bit above them, the bolt is the loudest. The narration will be much louder than all of this."]
open(LIST, "w", encoding="utf8").write("\n".join(o) + "\n"); print(f"peak {pk:.1f} dB"); [print(f"{ts(a)} {'' if not b else 'to ' + ts(b)} {name} {'' if lv is None else round(lv, 1)}") for a, b, _, name, lv in sorted(ROWS, key=lambda r: r[0])]
