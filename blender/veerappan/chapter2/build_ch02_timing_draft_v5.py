"""Chapter II in script order (PC, 25 Dec), 2 outputs from 1 list of shots (script v6: 1 new line, "And Tamil, as a language of government. In Karnataka."; from 3:14 on, everything is 6 s later than in v4; new since v3: the two-states map, the red strip, 4 s more at 3:33, 13 s more at the end):
  python -I build_ch02_timing_draft_v5.py draft <out.mp4> [first second] [last second]     the timing draft, 1280x720, the script's lines over the picture
  python -I build_ch02_timing_draft_v5.py guide <out.mp4> [first second] [last second]     the RECORDING GUIDE, 1920x1080 (user, 24 Dec: "a video like that only for my VO"): the picture clean on top,
        the line to read below it (grey = get ready, white = speak), the next line under it, the tone on the right (ch02_tone_cues.json), a bar that runs out with the line or the pause
Run in parts that start on a shot (0-82, 82-255, 255-418, 418-521), join with concat copy. The real edit is made in Premiere, and it follows the recording, not this file."""
import glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
GUIDE = sys.argv[1] == "guide"; OUT = sys.argv[2]; T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else 521
W, H, FPS = 1280, 720, 24; R = "S:/ACViO/Veerappan - The Man The Forest Hid/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
B = R + "05 Videos/Blender/Chapter II v1/CH02_"; C2 = R + "05 Videos/Graphics/CH02 v1/"; O = C2 + "Overlays/CH02_"; P = C2 + "Pages/CH02_"; WM = C2 + "Walk map 31 s/CH02_S08_walk-map_"; TS = C2 + "Two states map 12 s/CH02_S14_two-states_"
G = R + "05 Videos/Graphics/CH10 final v2/"; OV = G + "Overlays v3/CH10_"; cal = G + "Full graphics/CH10_S09a_calendar-the-first-trips_v2.mp4"
sec = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1]); RPD = lambda n: [OV + f"{n}_{k}_v3.mov" for k in ("routes", "places", "dates")]
S13 = B + "S13_viewfinder_v1.mp4"; S13 = S13 if os.path.exists(S13) else R + "03 Storyboard/Review sheets/CH02_S13_viewfinder_still_v3_001.png"
S10 = B + "S10_elephant_v3.mp4"; S10 = S10 if os.path.exists(S10) else B + "S10_elephant_v3_frames/f_%04d.png"
H10 = B + "S10_elephant_hold_v3.mp4"; H10 = H10 if os.path.exists(H10) else B + "S10_elephant_v3_frames/f_0001.png"
S12B = B + "S12b_bonfire-second-angle_v1.mp4"; S12B = (S12B, 0, None, [], "", None) if os.path.exists(S12B) else (B + "S12_bonfire_v3.mp4", 0, None, [], "STAND-IN: 16 s still missing here", (1.45, .60, .62))
# id, start, the line it starts on, parts: (picture, from second, seconds or None = to the end of the slot, layers [(file, from second)], note, zoom (factor, centre x, y) or None)
L = lambda *f: [(x, 0) for x in f]
SEG = [("S00 hut, rain", "0:00", None, [(B + "S04_hut-outside_v1.mp4", 0, None, L(O + "S00_chapter-card_v1.mov"), "", None)]),
 ("S01 telephone", "0:19", "31 July.", [(B + "S01_telephone_v1.mp4", 0, None, L(O + "S01_date_v1.mov"), "", None)]), ("S02 page", "0:30", "His magazine", [(P + "S02_news_page_v1.mp4", 0, None, [], "", None)]),
 ("S01 telephone, again", "0:46", "So he'll say yes", [(B + "S01_telephone_v1.mp4", 11, 5, [], "", None), (TS + "plate_v1.mp4", 0, 10.5, L(TS + "routes_v1.mov", TS + "places_v1.mov", TS + "dates_v1.mov"), "", None), (B + "S01_telephone_hold_v2.mp4", 0, None, [("CALLS", 0)], "hold", None)]),
 ("I05 Bengaluru", "1:22", "But what really moves", [(C2 + "CH02_I05_city-night_31s_plate_v1.mp4", 0, None, [], "", None)]),
 ("S09a calendar", "1:51", "2 August.", [(C2 + "CH02_S09a1_calendar-2-august_v1.mp4", .8, None, [], "", None)]), ("S03 footprints", "1:55", "Just before 7", [(B + "S03_footprints_v2.mp4", 2, None, [], "9 of its 16 s", None)]),
 ("CH10-S07 map", "2:04", "They walk at least", [(G + "Plates/CH10_S07_gopal-walks-in_plate_v2.mp4", 0, None, L(*RPD("S07_gopal-walks-in")), "", None)]),
 ("CH10-S06 map", "2:11", "Somewhere out here", [(G + "Plates/CH10_S06_camps-drift_plate_v2.mp4", 0, None, L(*RPD("S06_camps-drift")), "", None)]),
 ("S05 inside the hut", "2:25", "They're put in", [(B + "S05_hut-inside_v1.mp4", 0, None, L(O + "S05_days_v1.mov"), "", None)]), ("S06 the 10 demands", "2:48", "5 August.", [(P + "S06_demands_page_v4.mp4", 0, None, [], "", None)]),
 ("S07 statue", "3:20", "Then there's the statue", [(B + "S07_statue_v1.mp4", 1, None, [], "", None)]), ("S06 demands, again", "3:39", "But read the list", [(P + "S06_again_page_v3.mp4", 0, None, [], "", None)]),
 ("S12 bonfire", "4:15", "The police had", [(B + "S12_bonfire_v3.mp4", 0, 16, [], "", None), S12B]),
 ("S06b page", "4:47", "And the money?", [(P + "S06b_rumour_page_v2.mp4", 0, None, [], "", None)]),
 ("S08 camera and tent", "5:07", "In the forest, Gopal's", [(B + "S08_camera-tent_v1.mp4", 0, 16, [], "", None), (B + "S08_camera-tent_hold_v2.mp4", 0, None, [], "hold", None)]),
 ("S13 viewfinder", "5:46", "Getting him on tape", [(S13, 0, None, L(O + "S13_viewfinder_v1.mov"), "" if S13.endswith("mp4") else "still, the clip comes about 09:00", None)]),
 ("S09 page", "6:24", "He asks for just", [(P + "S09_tape_page_v1.mp4", 0, None, [], "", None)]), ("S09a calendar", "6:35", "16 August.", [(C2 + "CH02_S09a2_calendar-16-august_v1.mp4", .8, None, [], "", None)]),
 ("S09c page", "6:41", "That same day", [(P + "S09c_accusation_page_v2.mp4", 0, None, [], "", None)]),
 ("CH10-S08 walk map", "6:58", "In the forest, they walk", [(WM + "plate_v1.mp4", 0, None, L(WM + "routes_v1.mov", WM + "places_v1.mov", WM + "dates_v1.mov"), "", None)]),
 ("S10 elephant trick", "7:27", "Then some cowherds", [(H10, 0, 5, [], "hold", None), (S10, 0, None, [], "", None)]), ("S11 number 6", "7:48", "By late August", [(P + "S11_number-6_page_v3.mp4", 0, None, [], "", None)]), ("", "8:41", "END", [])]

# the script's spoken lines, each with its weight in words
HOWTO = {}; ITEMS = []
say, on, TONE = [], False, json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ch02_tone_cues.json"), encoding="utf8")); part_of, tone_of, pt, tn = [], [], "", ""
for l in open(R + "02 Script/Drafts/Veerappan_chapter_II_The_Hut_script_v6.md", encoding="utf8").read().replace("\r", "").split("\n"):
    if l.startswith("## A"): on = True
    if l.startswith("## What changed"): break
    l = l.strip(); pt = l[3:].replace("\u00b7", " ") if on and l.startswith("## ") else pt
    if not on or not l or l[0] in "#-" or l.startswith("**"): continue
    if l.startswith("["):
        w = 3.2 if "Long" in l else 1.6 if "Beat" in l else 4.5; say.append([None, w]); part_of.append(pt); tone_of.append(tn); continue
    tn = next((c for k, c in TONE if l.startswith(k)), tn); part_of.append(pt); tone_of.append(tn); l0 = l.replace("*", "")
    l = re.sub(r"\s*\([a-zA-Z-]*-[a-zA-Z-]*\)", "", l0); say.append([l, len(l.split()) + .6]); HOWTO[l] = l0
cut = [next(i for i, (l, _) in enumerate(say) if l and l.startswith(s[2])) if s[2] and s[2] != "END" else (0 if s[2] is None else len(say)) for s in SEG]
for i in range(len(cut) - 1): assert cut[i] < cut[i + 1], SEG[i][0]
cap = []                                                       # (start, end, words)
for i in range(len(SEG) - 1):
    a, b = sec(SEG[i][1]), sec(SEG[i + 1][1]); part = say[cut[i]:cut[i + 1]]; lead = 4 if i == 0 else 0; k = (b - a - lead) / sum(w for _, w in part); t = a + lead
    for l, w in part:
        if l: cap.append((t, t + w * k, l))
        ITEMS.append((t, t + w * k, l)); t += w * k
    if len(sys.argv) > 5: print(f"{SEG[i][1]} {SEG[i][0]:<22} {sum(len(l.split()) for l, _ in part if l) / (b - a) * 60:5.0f} words a minute")
if len(sys.argv) > 5: sys.exit()
ring = next(c[0] for c in cap if c[2].startswith("13 times")) - 10.6             # the counter of calls reaches 13 after 10.6 s: on the words "13 times"

def reader(part, length, t):
    pic, ss, _, layers, _, zoom = part; img = pic.endswith("0001.png") or "%" not in pic and pic.endswith(".png"); a = [FF, "-v", "error", "-threads", "3"]
    if img: a += ["-loop", "1", "-framerate", "24", "-i", pic]
    elif "%" in pic: a += ["-framerate", "24", "-i", pic]
    else: a += (["-stream_loop", "-1"] if "S13_" in pic else []) + ["-ss", f"{ss}", "-i", pic]
    fc = "[0]scale=1280:720:in_color_matrix=bt709:flags=bicubic,format=gbrp,tpad=stop_mode=clone:stop_duration=60[v0]"
    if zoom: z, cx, cy = zoom; w, h = int(1920 / z) // 2 * 2, int(1080 / z) // 2 * 2; fc = f"[0]crop={w}:{h}:{int((1920 - w) * cx)}:{int((1080 - h) * cy)}," + fc[3:]
    for i, (l, ls) in enumerate(layers):
        wait = 0
        if l == "CALLS": l = O + "S01_calls_v1.mov"; wait = max(0, ring - t)
        assert os.path.exists(l), l
        a += ["-threads", "3", "-ss", f"{ls}", "-i", l]; fc += f";[{i + 1}]scale=1280:720:flags=bicubic,setpts=PTS+{wait:.3f}/TB[l{i}];[v{i}][l{i}]overlay=eof_action=pass:format=gbrp[v{i + 1}]"
    return subprocess.Popen(a + ["-filter_complex", fc + f";[v{len(layers)}]format=bgr24[o]", "-map", "[o]", "-r", "24", "-t", f"{length:.4f}", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)

fb, fs = (ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", z) for z in (30, 17)); memo = {}
def text(words, small):
    if (words, small) in memo: return memo[words, small]
    f = fs if small else fb; im = Image.new("L", (W, 110 if not small else 34)); d = ImageDraw.Draw(im); lines, cur = [], ""
    for w in words.split(" "):
        if cur and d.textlength(cur + " " + w, font=f) > (1240 if small else 1040): lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); y = (104 - len(lines) * 40) // 2 if not small else 6
    for l in lines: d.text((24 if small else (W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=255); y += 40
    memo.clear() if len(memo) > 40 else None; memo[words, small] = np.asarray(im, np.float32)[..., None] / 255; return memo[words, small]

CW, CH = (1920, 1080) if GUIDE else (W, H)
wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{CW}x{CH}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-g", "48", "-threads", "3", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
F = lambda z, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("seguisb.ttf" if b else "segoeui.ttf"), z)
BG, WHITE, GREY, DIM, GOLD = (7, 28, 26), (242, 240, 233), (133, 137, 132), (98, 103, 98), (255, 212, 154); f56, f34, f30, f26, f22 = F(56), F(34, False), F(32, False), F(26), F(22, False); START = [x[0] for x in ITEMS]; END = sec(SEG[-1][1])
def wrap(d, s, f, w):
    out, cur = [], ""
    for x in s.split(" "):
        if cur and d.textlength(cur + " " + x, font=f) > w: out.append(cur); cur = x
        else: cur = (cur + " " + x).strip()
    return out + [cur]
pages = {}
def guide_page(i, scene):
    """everything on the page that doesn't move while item i runs; the picture's place stays empty"""
    if (i, scene) in pages: return pages[i, scene]
    im = Image.new("RGB", (CW, CH), BG); d = ImageDraw.Draw(im); a, b, l = ITEMS[i]; nx = [j for j in range(i + 1, len(ITEMS)) if ITEMS[j][2]]; pause = l is None
    main = HOWTO.get(l, l) if l else (HOWTO.get(ITEMS[nx[0]][2], ITEMS[nx[0]][2]) if nx else ""); after = ITEMS[nx[1 if pause else 0]][2] if len(nx) > (1 if pause else 0) else ""
    ls = wrap(d, main, f56, 1640); y = 742 + (150 - 72 * len(ls)) // 2
    for s in ls: d.text(((CW - d.textlength(s, font=f56)) / 2, y), s, font=f56, fill=DIM if pause else WHITE); y += 72
    if after:
        s = wrap(d, after, f34, 1600); s = s[0] + (" ..." if len(s) > 1 else ""); d.text(((CW - d.textlength(s, font=f34)) / 2, 962), s, font=f34, fill=GREY if not pause else DIM)
    k = i if not pause else (nx[0] if nx else i); y = 60
    d.text((1632, y), "TONE", font=f22, fill=GREY); y += 38
    for s in wrap(d, tone_of[k], f30, 262): d.text((1632, y), s, font=f30, fill=GOLD); y += 42
    y = 60; d.text((28, y), "PART", font=f22, fill=GREY); y += 36
    for s in wrap(d, re.sub(r"\s+", " ", part_of[k]), F(32), 270): d.text((28, y), s, font=F(32), fill=WHITE); y += 42
    if pause: d.text((28, 640), "PAUSE", font=F(40), fill=GOLD)
    pages.clear() if len(pages) > 12 else None; pages[i, scene] = np.asarray(im)[:, :, ::-1].copy(); return pages[i, scene]
clock = {}
def guide_frame(pic, now, scene):
    i = max(0, int(np.searchsorted(START, now + 1e-6, "right")) - 1); f = guide_page(i, scene).copy(); f[0:720, 320:1600] = pic; a, b, l = ITEMS[i]; u = min(1, max(0, (now - a) / (b - a))) if now >= a else 0
    c = GOLD[::-1] if l is None else (170, 178, 172); x = int(620 * (1 - u)); f[918:922, 340:1580] = (44, 52, 48); f[918:922, 960 - x:960 + x] = c                      # runs out from both ends
    f[1066:1070, 0:CW] = (40, 48, 44); f[1066:1070, 0:int(CW * now / END)] = (120, 160, 190)
    s = f"{int(now) // 60}:{int(now) % 60:02d} / {END // 60}:{END % 60:02d}"
    if s not in clock:
        clock.clear(); im = Image.new("RGB", (280, 44), BG); ImageDraw.Draw(im).text((0, 4), s, font=f26, fill=WHITE); clock[s] = np.asarray(im)[:, :, ::-1]
    f[1008:1052, 28:308] = clock[s]; return f
made = 0
for i in range(len(SEG) - 1):
    a, b = sec(SEG[i][1]), sec(SEG[i + 1][1]); t = a
    for part in SEG[i][3]:
        n = round((min(b, t + part[2]) - t if part[2] else b - t) * FPS); e = t + n / FPS
        if e > T0 and t < T1:
            assert T0 <= t and e <= T1, "cut the parts on a shot's start"; assert "%" in part[0] or os.path.exists(part[0]), part[0]
            p = reader(part, n / FPS, t); fr = None
            for j in range(n):
                q = p.stdout.read(W * H * 3)
                if len(q) == W * H * 3: fr = np.frombuffer(q, np.uint8).reshape(H, W, 3)
                else: assert fr is not None and j > n - 3, f"{part[0]} ends {n - j} frames early"
                now = t + j / FPS
                if GUIDE: wr.stdin.write(guide_frame(fr, now, SEG[i][0]).tobytes()); made += 1; continue
                f = fr.astype(np.float32); f[H - 118:] *= .38; c = [x for x in cap if x[0] <= now < x[1]]
                if c: f[H - 112:H - 2] += (235 - f[H - 112:H - 2]) * text(c[0][2], False)
                m = text(f"TIMING DRAFT v5   {int(now) // 60}:{int(now) % 60:02d}   {SEG[i][0]}" + (f"   ({part[4]})" if part[4] else ""), True); f[:34] *= .5; f[:34] += (200 - f[:34]) * m
                wr.stdin.write(np.clip(f + .5, 0, 255).astype(np.uint8).tobytes()); made += 1
            p.kill(); print(SEG[i][1], SEG[i][0], part[4], n, "frames", flush=True)
        t = e
wr.stdin.close(); print("encode", wr.wait(), made, "frames", OUT, flush=True)
