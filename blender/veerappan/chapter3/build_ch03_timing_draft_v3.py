"""Chapter III in script order, makes CH03_timing_draft_v2.mp4 (Mac, 25 Dec 2026). Same as the script v2 (which made the draft v1), but S02 and S14 are the stretched clips (stretch_clip.py): their own camera move lasts until the cut. A push of 2 to 3 % on the last frame was measured and still looks frozen (0.3 px a second).
Before: the TIMING DRAFT v2 (Mac, 24 Dec 2026). v1 plus the PC's changes a to e of 22:49: M.M. Hills and the door hold on a moving 4K still, the years land on their words, the rewind sound sits on the rewind. Script v4 spread evenly at 92 words a minute, the pauses in it, every shot starts on its line.
  python -I build_ch03_timing_draft_v3.py list <out.md>                               the list: every line, its time, what's on screen, and the places where they don't fit
  python -I build_ch03_timing_draft_v3.py draft <out.mp4> [first second] [last second]     1280x720, silent. Run in parts that start on a shot, join with concat copy
  python -I build_ch03_timing_draft_v3.py frames <out.jpg> 14.5 30 ...                 single frames on 1 sheet (light: no encode)
  python -I build_ch03_timing_draft_v3.py times                                       the seconds after the seasons shot starts at which 1996, 1997, 1998, 1999 are spoken, and its length
A clip that isn't rendered yet is replaced by its approved still, with a slow push; a clip that is too short goes on as a slow push of its last frame. Both are written on the strip on top."""
import json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1280, 720, 24; HOME = os.path.expanduser("~"); R = HOME + "/ACViO/Veerappan - The Man The Forest Hid/"; WPM = 92
BL = R + "05 Videos/Blender/Chapter III v1/CH03_"; G = R + "05 Videos/Graphics/"; C3 = G + "CH03 v1/"; M = C3 + "Maps/CH03_"; P = C3 + "Pages/CH03_"; O = C3 + "Overlays/CH03_"; K = C3 + "Calendars/CH03_"; ST = R + "03 Storyboard/Review sheets/CH03_"
C10 = G + "CH10 final v2/"; SWI = G + "Flashback switch/"; TAPE = SWI + "For any cut/SWITCH_tape-lines_rewind-short_v1.mov"
def clip(n, still): c = BL + n + ".mp4"; return c if os.path.exists(c) else ST + still + ".png"
S02, S03, S06 = clip("S02_verandah_stretched_v1", "S02_verandah_still_v5_first"), clip("S03_forest-road_v2", "S03_forest-road_still_v9_240"), clip("S06_mmhills_v1", "S06_mmhills_still_v3")
S06L, S09L = clip("S06_mmhills_long_v1", "S06_mmhills_still_v3"), clip("S09_door_long_v1", "S09_door_still_v3_first")
S09, S13, S14 = clip("S09_door_v2", "S09_door_still_v3_first"), clip("S13_court_v2", "S13_court_still_v5_middle"), clip("S14_bench_stretched_v1", "S14_bench_still_v4_first")
mp = lambda n, *k: [(M + n + "_" + x + "_v1.mov", 0, 0) for x in k]; L = lambda f, ss=0, wait=0: (f, ss, wait)
# the shots: (id, the line it starts on, seconds earlier (-) or later (+), parts). part: (picture, from its second, seconds or None = to the next shot, layers [(file, from its second, waits)], what to see)
SEG = [("S00 page, card", None, 0, [(G + "CH02 v1/Pages/CH02_S11_number-6_page_v3.mp4", 40, None, [L(O + "S00_chapter-card_v1.mov", 0, 1.0)], "demand 6, typed page. The card III / THE JAIL")]),
 ("SW1 rewind", "19 May 1992.", -4.2, [(G + "CH02 v1/Pages/CH02_S11_number-6_page_v3.mp4", 52, 2.25, [L(TAPE), L(SWI + "Flashback 2 to 7/SWITCH_FB3_in_counter_v1.mov")], "the film winds back, 2000 to 1992"),
    (M + "S01_ramapura-map_plate_v1.mp4", 0, None, [L(TAPE, 2.25), L(SWI + "Flashback 2 to 7/SWITCH_FB3_in_counter_v1.mov", 2.25), L(M + "S01_ramapura-map_places_v1.mov", 0), L(M + "S01_ramapura-map_dates_v1.mov", 0, 1.75)], "S01 map: Ramapura, 19 May 1992")]),
 ("S02 verandah", "It's a hot night.", 0, [(S02, 0, None, [], "the empty verandah at night")]),
 ("S02b page", "3 months later, an ambush.", 0, [(P + "S02b_ambush_page_v1.mp4", 1, None, [], "14 August 1992, 6 policemen and an informer. The name lights up")]),
 ("S03m map", "9 April 1993.", 0, [(M + "S03m_forest-road-map_plate_v1.mp4", 0, None, mp("S03m_forest-road-map", "routes", "places", "dates"), "the road near Palar, 9 April 1993")]),
 ("S03 forest road", "Policemen. Forest watchers.", 0, [(S03, 0, None, [], "the empty road in the morning")]),
 ("S04 dust", "[sound: a bus engine", 0, [(S03 if S03.endswith("mp4") else ST + "S03_forest-road_still_v9_end.png", "end", None, [L(O + "S04_dust_v1.mov")], "the same road, dust rolls over it and thins")]),
 ("S05 map", "After that, both states", 0, [(M + "S05_villages-map_plate_v1.mp4", 0, None, mp("S05_villages-map", "routes", "places"), "the villages, the 2 states, Delhi's men")]),
 ("S05b page", "A young man from that village", 0, [(P + "S05b_two-sides_page_v1.mp4", 0, None, [], "his words: threat from two sides")]),
 ("S06 M.M. Hills", "The task force had camps", 0, [(S06L, 0, None, [L(O + "S07a_243-heard_v1.mov", 0, "His panel hears")], "the hills, a camp far away. The card 243 people heard")]),
 ("S07b black", "The task force has its answer.", 0, [(P + "S07b_answer_black_v1.mp4", 0, None, [], "3 lines on black: the task force, the panel, the finding")]),
 ("S07c black", "11 women told the panel", 0, [("BLACK", 0, None, [], "nothing, on purpose")]),
 ("S07d 66 lights", "Then it counts the dead.", 0, [(P + "S07d_66-lights_black_v1.mp4", 1, None, [], "66 lights, 36 turn amber")]),
 ("S07e page", "So who was punished?", 0, [(P + "S07e_punished_page_v1.mp4", 1, None, [], "2007: 89 victims. 2012: not one identified")]),
 ("S08 jail wall, evening", "And the people they arrested?", 0, [(BL + "S08_jail-wall_evening_v2.mp4", 0, None, [], "the jail wall from outside, evening")]),
 ("S08b page", "They're charged as terrorists", 0, [(P + "S08b_tada_page_v1.mp4", 0, None, [], "TADA, then 23 May 1995: the law runs out")]),
 ("S08 seasons", "In 1996, the Supreme Court", 0, [(BL + "S08_jail-wall_seasons_v4.mp4", 0, None, [L(BL + "S08_rain_v2.mov"), L(O + "S08_years_v2.mov")], "the wall through 4 seasons, rain on top, 1996 to 1999")]),
 ("S09 door", "By the time Rajkumar is taken", 0, [(S09L, 0, None, [L(O + "S09_51-people_v1.mov", 0, 1.9)], "the jail's door. The card 51 people")]),
 ("S10 50 lights", "For the landmine, a court", 0, [(P + "S10_50-lights_black_v1.mp4", 0, None, [], "50 lights, 4 turn amber, 2001")]),
 ("SW2 back to 2000", "3 August. The list", -4.0, [("BLACK", 0, 2.25, [L(TAPE), L(O + "SW2_counter-2001-2000_v1.mov")], "the film winds back 1 year, 2001 to 2000"),
    (K + "S11_calendar-3-august_v1.mp4", 0, None, [L(TAPE, 2.25)], "S11 calendar: 3 August, day 5")]),
 ("I05 Bengaluru", "Karnataka's ministers", 0, [(G + "CH02 v1/CH02_I05_city-night_31s_plate_v1.mp4", 8, None, [], "Bengaluru at night")]),
 ("S11b calendar", "2 days later, it's decided.", 0, [(K + "S11b_calendar-3-to-5-august_v1.mp4", .4, None, [], "3 to 5 August, day 7")]),
 ("S12 page", "6 August. Day 8.", 0, [(P + "S12_answer_page_v1.mp4", 0, 10.0, [L(O + "S12_day-8_v1.mov")], "both governments answer. 6 August, day 8"), (P + "S12_answer_page_v1.mp4", 12.5, None, [L(O + "S12_day-8_v1.mov", 10.0)], "the murder cases stay, all 51 can ask for bail")]),
 ("S13 court", "10 August. The state's lawyer", 0, [(S13, 0, None, [], "the court in Mysuru, from outside")]),
 ("S11c calendar", "19 August. The judge", 0, [(K + "S11c_calendar-19-and-28-august_v1.mp4", .5, None, [], "19 August, day 21, then 28 August, day 30")]),
 ("S09 door, again", "₹10,000 each.", 0, [(S09, 2, None, [], "the door, still shut")]),
 ("S14 bench", "But one man has been", 0, [(S14, 0, None, [], "a bench in a court corridor, a file on it")]),
 ("S02b page, again", "He had a son", 0, [(P + "S02b_again_page_v1.mp4", 0, None, [], "the same page, the name already lit")]),
 ("S15 map", "So he's gone to Delhi.", 0, [(M + "S15_delhi-map_plate_v1.mp4", 0, None, mp("S15_delhi-map", "routes", "places"), "Mysuru to Delhi")]),
 ("S11d calendar", "29 August. That morning", 0, [(K + "S11d_calendar-29-august_v1.mp4", 0, None, [], "29 August, day 31")]),
 ("CH10-S06 map", "He's carrying papers", 0, [(C10 + "Plates/CH10_S06_camps-drift_plate_v2.mp4", 0, None, [L(C10 + "Overlays v3/CH10_S06_camps-drift_routes_v3.mov"), L(O + "S15b_29-august_v1.mov")], "the zone in the forest where the camps move")]),
 ("S16 black", "And in Delhi, the judges", 0, [(P + "S16_29-august_black_v1.mp4", 0, None, [], "the date alone on black, then nothing")]),
 ("S09 door, last", "In Mysuru, the door", 0, [(S09, 7, None, [], "the door stays shut")])]

# ---------------------------------------------------------------- the script's lines, spread evenly
say, on, part = [], False, ""
for l in open(R + "02 Script/Drafts/Veerappan_chapter_III_The_Jail_script_v4.md", encoding="utf8").read().replace("\r", "").split("\n"):
    l = l.strip()
    if l.startswith("## A"): on = True
    if l.startswith("## Your call"): break
    if on and l.startswith("## "): part = l[3:]
    if not on or not l or l[0] in "#-" or l.startswith("**"): continue
    if l.startswith("["): say.append([l, None, 3.2 if "Long" in l else 1.6 if "Beat" in l else 4.5, part]); continue
    l = re.sub(r"\s*\([a-zA-Z-]*-[a-zA-Z- ]*\)", "", l.replace("*", "")); say.append([l, l, len(l.split()) + .6, part])
words = sum(len(x[1].split()) for x in say if x[1]); k = words / WPM * 60 / sum(x[2] for x in say); t = 0.; ITEMS = []
for key, l, w, part in say: ITEMS.append((t, t + w * k, l, key, part)); t += w * k
END = round((t + 1.5) * FPS) / FPS; cap = [(a, b, l) for a, b, l, _, _ in ITEMS if l]; snap = lambda x: round(x * FPS) / FPS
def at(s): m = [a for a, _, _, key, _ in ITEMS if key.startswith(s)]; assert len(m) == 1, (s, m); return m[0]
START = [snap(0 if s[1] is None else at(s[1]) + s[2]) for s in SEG] + [END]; assert all(b - a > 1 for a, b in zip(START, START[1:]))
if sys.argv[1] == "times": i = next(i for i, x in enumerate(SEG) if x[0] == "S08 seasons"); print(*[f"{at(y) - START[i]:.2f}" for y in ("In 1996", "1997.", "1998.", "1999.")], f"{START[i + 1] - START[i]:.2f}"); sys.exit()
_d = {}
def dur(f):
    if f == "BLACK" or f.endswith(".png"): return None
    if f not in _d: _d[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout or 0) if os.path.exists(f) else 0.
    return _d[f]
PARTS = []                                                                # (shot, start, length, picture, from, layers, what, note, seconds of real picture)
for i, (sid, _, _, ps) in enumerate(SEG):
    t = START[i]
    for j, (pic, ss, n, ly, what) in enumerate(ps):
        e = START[i + 1] if n is None else snap(t + n); d = dur(pic); real = e - t; note = ""
        if ss == "end": ss = 0 if d is None else d - 1 / FPS
        elif d: real = min(e - t, d - ss)
        if pic.endswith(".png"): note = "STILL, clip not ready"
        elif d == 0: note = "MISSING"
        elif real < e - t - .3 and pic != "BLACK": note = f"{e - t - real:.0f} s hold at the end"
        PARTS.append([sid, t, e - t, pic, ss, [(f, s0, (snap(max(0, at(w) - t - .8)) if isinstance(w, str) else w)) for f, s0, w in ly], what, note, real]); t = e

if sys.argv[1] == "list":
    ts = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"; o = ["# Chapter III - The Jail - timing list v3", "", f"_Made by `build_ch03_timing_draft_v3.py` on the Mac, 24 Dec 2026. Script v4: {words} words at {WPM} a minute, pauses inside. Length {ts(END)}. The times follow the recording once it's there._", "", "| Time | Seconds | Shot | On screen | The words |", "|---|---|---|---|---|"]
    for sid, t, n, pic, ss, ly, what, note, real in PARTS:
        w = " ".join(l if l else f"_{key}_" for a, b, l, key, _ in ITEMS if t - .05 <= a < t + n - .05); o.append(f"| {ts(t)} | {n:.1f} | {sid} | {what}{' **(' + note + ')**' if note else ''} | {w} |")
    miss = sorted({f for p in PARTS for f in [p[3]] + [x[0] for x in p[5]] if f != "BLACK" and not os.path.exists(f)}); open(sys.argv[2], "w", encoding="utf8").write("\n".join(o) + "\n"); print("\n".join(o)); print("\nnot there yet:", *[os.path.basename(m) for m in miss], sep="\n  "); sys.exit()

# ---------------------------------------------------------------- the picture
def reader(p, frm=0., n=None):
    sid, t, length, pic, ss, layers, *_ = p; n = n or length; d = dur(pic); a = ["ffmpeg", "-v", "error", "-threads", "2"]
    if pic == "BLACK" or d == 0: a += ["-f", "lavfi", "-i", "color=black:s=1280x720:r=24"]
    elif d is None: a += ["-loop", "1", "-framerate", "24", "-i", pic]
    else: a += ["-ss", f"{max(0, min(ss + frm, d - 1.5 / FPS)):.4f}", "-i", pic]
    fc = "[0]scale=1280:720:in_color_matrix=bt709:flags=bicubic,format=gbrp,tpad=stop_mode=clone:stop_duration=60[v0]"; m = 0
    for f, s0, wait in layers:
        if not os.path.exists(f) or s0 + frm - wait >= dur(f) - .05: continue
        a += ["-threads", "2", "-ss", f"{s0 + max(0, frm - wait):.4f}", "-i", f]; m += 1
        fc += f";[{m}]scale=1280:720:in_color_matrix=bt709:flags=bicubic,setpts=PTS-STARTPTS+{max(0, wait - frm):.4f}/TB[l{m}];[v{m - 1}][l{m}]overlay=eof_action=pass:format=gbrp[v{m}]"
    return subprocess.Popen(a + ["-filter_complex", fc + f";[v{m}]format=bgr24[o]", "-map", "[o]", "-r", "24", "-t", f"{n:.4f}", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"; fb, fs = ImageFont.truetype(FONT, 29), ImageFont.truetype(FONT, 17); memo = {}
def text(words, small):
    if (words, small) in memo: return memo[words, small]
    f = fs if small else fb; im = Image.new("L", (W, 34 if small else 110)); d = ImageDraw.Draw(im); lines, cur = [], ""; words_ = words.replace("₹", "Rs ")
    for w in words_.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > (1240 if small else 1040): lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); y = 6 if small else (104 - len(lines) * 40) // 2
    for l in lines: d.text((24 if small else (W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=255, stroke_width=0 if small else 1); y += 40
    memo.clear() if len(memo) > 40 else None; memo[words, small] = np.asarray(im, np.float32)[..., None] / 255; return memo[words, small]
def finish(fr, p, now):
    sid, t, n, pic, ss, ly, what, note, real = p; u = now - t; z = 0.
    if pic.endswith(".png"): z = .004 * u
    elif u > real and pic != "BLACK": z = .004 * (u - real) * min(1, (u - real) / 1.5)          # the move doesn't stop when the clip does
    if z: fr = cv2.warpAffine(fr, np.float32([[1 + z, 0, -z * W / 2], [0, 1 + z, -z * H / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = fr.astype(np.float32); f[H - 118:] *= .38; c = [x for x in cap if x[0] <= now < x[1]]
    if c: f[H - 112:H - 2] += (235 - f[H - 112:H - 2]) * text(c[0][2], False)
    m = text(f"TIMING DRAFT v2   {int(now) // 60}:{int(now) % 60:02d}   {sid}" + (f"   ({note})" if note else ""), True); f[:34] *= .5; f[:34] += (200 - f[:34]) * m
    return np.clip(f + .5, 0, 255).astype(np.uint8)
if sys.argv[1] == "frames":
    o = []
    for x in map(float, sys.argv[3:]):
        p = next(p for p in PARTS if p[1] <= x < p[1] + p[2]); r = reader(p, x - p[1], 1 / FPS); q = r.stdout.read(W * H * 3); r.kill(); o.append(cv2.resize(finish(np.frombuffer(q, np.uint8).reshape(H, W, 3), p, x), (640, 360), interpolation=cv2.INTER_AREA))
    while len(o) % 4: o.append(np.zeros_like(o[0]))
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(o[i:i + 4]) for i in range(0, len(o), 4)]), [1, 90]); sys.exit()
OUT = sys.argv[2]; T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else END; made = 0
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-g", "48", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for p in PARTS:
    if not T0 - 1e-6 <= p[1] < T1 - 1e-6: continue
    r = reader(p); n = round(p[2] * FPS); fr = None
    for j in range(n):
        q = r.stdout.read(W * H * 3)
        if len(q) == W * H * 3: fr = np.frombuffer(q, np.uint8).reshape(H, W, 3)
        else: assert fr is not None and j > n - 3, f"{p[3]} ends {n - j} frames early"
        wr.stdin.write(finish(fr, p, p[1] + j / FPS).tobytes()); made += 1
    r.kill(); print(f"{p[1]:.1f}", p[0], p[7], n, "frames", flush=True)
wr.stdin.close(); print("encode", wr.wait(), made, "frames", OUT, flush=True)
