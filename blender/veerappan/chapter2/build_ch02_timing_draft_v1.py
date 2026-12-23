"""Chapter II timing draft (PC, 23 Dec): stills and finished clips in script order, the script's lines on screen, no sound. For reading along and
feeling the pace, nothing here is final. A finished clip in "Chapter II v1" replaces its still by itself. Needs the stills in <dir> (pages/, green/, fire/).
  python -I build_ch02_timing_draft_v1.py <stills dir> <out.mp4> [first second] [last second]"""
import glob, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(2); D, OUT = sys.argv[1:3]; T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else 498
W, H, FPS = 1280, 720, 24; R = "S:/ACViO/Veerappan - The Man The Forest Hid/"; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
RS = R + "03 Storyboard/Review sheets/CH02_"; G = R + "05 Videos/Graphics/CH10 final v2/"; OV = G + "Overlays v3/CH10_"; PG = lambda p: sorted(glob.glob(f"{D}/pages/{p}/frame-*.png"))
sec = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1])
cal = G + "Full graphics/CH10_S09a_calendar-the-first-trips_v2.mp4"
# id, start, the line it starts on, pictures or (clip, first s, last s, [layers])
SEG = [("S00 hut, rain", "0:00", None, [RS + "S00_chapter-card_v1_over-hut.png", RS + "S04_hut-outside_still_v1_start.png", D + "/green/s04.png"]),
 ("S01 telephone", "0:19", "31 July.", [RS + "S01_telephone_still_v1_start.png", RS + "S01_telephone_still_v1_end.png"]), ("S02 page", "0:30", "His magazine", PG("S02-news")),
 ("S01 telephone, again", "0:46", "So he'll say yes", [RS + "S01_telephone_still_v1_end.png"]), ("I05 Bengaluru", "1:22", "But what really moves", (R + "05 Videos/Blender/CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4", 0, 20, [])),
 ("S09a calendar", "1:51", "2 August.", (cal, 0, 3.45, [])), ("S03 footprints", "1:55", "Just before 7", [D + "/green/s03.png"]),
 ("CH10-S07 map", "2:04", "They walk at least", (G + "Plates/CH10_S07_gopal-walks-in_plate_v2.mp4", 0, 7, [OV + f"S07_gopal-walks-in_{k}_v3.mov" for k in ("routes", "places", "dates")])),
 ("CH10-S06 map", "2:11", "Somewhere out here", (G + "Plates/CH10_S06_camps-drift_plate_v2.mp4", 0, 14, [OV + f"S06_camps-drift_{k}_v3.mov" for k in ("routes", "places", "dates")])),
 ("S05 inside the hut", "2:25", "They're put in", [RS + "S05_hut-inside_still_v1_day.png", RS + "S05_hut-inside_still_v1_night.png"] * 2), ("S06 the 10 demands", "2:48", "5 August.", PG("S06-demands")),
 ("S07 statue", "3:14", "Then there's the statue", [RS + "S07_covered-statue_still_v1_start.png", RS + "S07_covered-statue_still_v1_end.png"]), ("S06 demands, again", "3:33", "But read the list", PG("S06-again")),
 ("S12 bonfire", "4:05", "The police had", [f"{D}/fire/t_{k}.png" for k in (60, 130, 200, 280, 384)]), ("S06b page", "4:37", "And the money?", PG("S06b-rumour")),
 ("S08 camera and tent", "4:57", "In the forest, Gopal's", [D + "/green/s08.png"]), ("S13 viewfinder", "5:36", "Getting him on tape", [D + "/green/s13.png"]), ("S09 page", "6:14", "He asks for just", PG("S09-tape")),
 ("S09a calendar", "6:25", "16 August.", (cal, 3.5, 8, [])), ("S09c page", "6:31", "That same day", PG("S09c-accusation")),
 ("CH10-S08 map", "6:48", "In the forest, they walk", (G + "Plates/CH10_S08_survey_plate_v2.mp4", 0, 10, [OV + f"S08_survey_{k}_v3.mov" for k in ("routes", "places", "dates")])),
 ("S10 elephant trick", "7:17", "Then some cowherds", [D + "/green/s10.png"]), ("S11 number 6", "7:38", "By late August", PG("S11-number-6")), ("", "8:18", "END", [])]
CLIP = {k: sorted(glob.glob(R + f"05 Videos/Blender/Chapter II v1/CH02_{k}_*.mp4")) for k in ("S01", "S03", "S04", "S05", "S07", "S08", "S10", "S12", "S13")}

# the script's spoken lines, each with its weight in words
say, on = [], False
for l in open(R + "02 Script/Drafts/Veerappan_chapter_II_The_Hut_script_v2.md", encoding="utf8").read().replace("\r", "").split("\n"):
    if l.startswith("## A"): on = True
    if l.startswith("## What changed"): break
    l = l.strip()
    if not on or not l or l[0] in "#-" or l.startswith("**"): continue
    if l.startswith("["):
        w = 3.2 if "Long" in l else 1.6 if "Beat" in l else 4.5; say.append([None, w]); continue
    l = re.sub(r"\s*\([a-zA-Z-]*-[a-zA-Z-]*\)", "", l).replace("*", ""); say.append([l, len(l.split()) + .6])
cut = [next(i for i, (l, _) in enumerate(say) if l and l.startswith(s[2])) if s[2] and s[2] != "END" else (0 if s[2] is None else len(say)) for s in SEG]
for i in range(len(cut) - 1): assert cut[i] < cut[i + 1], SEG[i][0]
cap = []                                                       # (start, end, words)
for i in range(len(SEG) - 1):
    a, b = sec(SEG[i][1]), sec(SEG[i + 1][1]); part = say[cut[i]:cut[i + 1]]; lead = 4 if i == 0 else 0; k = (b - a - lead) / sum(w for _, w in part); t = a + lead
    for l, w in part:
        if l: cap.append((t, t + w * k, l))
        t += w * k
    print(f"{SEG[i][1]} {SEG[i][0]:24s} {sum(w for l, w in part if l) / (b - a) * 60:4.0f} words a minute", flush=True)

def reader(c, f0, f1, layers):
    n = ["-ss", f"{f0}"]; a = [FF, "-v", "error"] + n + ["-i", c]
    for l in layers: a += n + ["-i", l]
    fc = "[0]scale=1280:720:in_color_matrix=bt709:flags=bicubic,format=gbrp[v0]"
    for i in range(len(layers)): fc += f";[{i + 1}]scale=1280:720:flags=bicubic[l{i}];[v{i}][l{i}]overlay=eof_action=pass:format=gbrp[v{i + 1}]"
    p = subprocess.Popen(a + ["-filter_complex", fc + f";[v{len(layers)}]format=bgr24[o]", "-map", "[o]", "-r", "24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); st = dict(i=-1, im=None)
    def get(i):
        while st["i"] < i:
            b = p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            st["im"] = np.frombuffer(b, np.uint8).reshape(H, W, 3); st["i"] += 1
        return st["im"]
    return get, p

def still(path):
    im = Image.open(path).convert("RGB"); w, h = im.size
    if w / h > 1.79 or w / h < 1.76: s = min(w / 16, h / 9); im = im.crop((int((w - s * 16) / 2), int((h - s * 9) / 2), int((w + s * 16) / 2), int((h + s * 9) / 2)))
    return np.asarray(im.resize((1408, 792), Image.LANCZOS))[..., ::-1].copy()                                    # 10% spare for the slow push

fb, fs = (ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", z) for z in (30, 17)); memo = {}
def text(key, words, small):
    if key in memo: return memo[key]
    f = fs if small else fb; im = Image.new("L", (W, 110 if not small else 34)); d = ImageDraw.Draw(im); lines, cur = [], ""
    for w in words.split():
        if d.textlength(cur + " " + w, font=f) > 1040: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); y = (104 - len(lines) * 40) // 2 if not small else 6
    for l in lines: d.text((24 if small else (W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=255); y += 40
    memo.clear() if len(memo) > 40 else None; memo[key] = np.asarray(im, np.float32)[..., None] / 255; return memo[key]

wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "3", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(len(SEG) - 1):
    a, b = sec(SEG[i][1]), sec(SEG[i + 1][1]); src = SEG[i][3]
    if b <= T0 or a >= T1: continue
    key = SEG[i][0].split()[0]; ready = CLIP.get(key if key != "S00" else "S04") if "page" not in SEG[i][0] else None
    if ready and "again" not in SEG[i][0]: src = (ready[-1], 0, 99, [])
    if isinstance(src, tuple):
        dur = src[2] - src[1]
        if dur > 60: c = cv2.VideoCapture(src[0]); dur = c.get(7) / 24 - .1; c.release()
        get, proc = reader(src[0], src[1], src[2], src[3]); slow = max(1, (b - a) / dur); kind = "finished clip" if slow < 1.05 else f"finished clip, slowed {slow:.1f}x"
    else: ims = [still(p) for p in src]; kind = "still"; assert ims, SEG[i][0]
    for n in range(round((b - a) * FPS)):
        t = a + n / FPS; u = n / ((b - a) * FPS)
        if isinstance(src, tuple): fr = get(int(n / slow)).astype(np.float32)
        else:
            x = u * len(ims); k = min(int(x), len(ims) - 1); fade = 12 / ((b - a) * FPS / len(ims)); im = ims[k]
            if k + 1 < len(ims) and x - k > 1 - fade: m = (x - k - 1 + fade) / fade; im = cv2.addWeighted(ims[k], 1 - m, ims[k + 1], m, 0)
            z = .909 * (1 + .06 * u); M = np.float32([[z, 0, W / 2 - 704 * z], [0, z, H / 2 - 396 * z]]); fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
        if not T0 <= t < T1: continue
        fr[H - 118:] *= .38; now = [c for c in cap if c[0] <= t < c[1]]
        if now: m = text(now[0], now[0][2], False); fr[H - 112:H - 2] += (235 - fr[H - 112:H - 2]) * m
        m = text((i, int(t)), f"TIMING DRAFT   {int(t) // 60}:{int(t) % 60:02d}   {SEG[i][0]}   ({kind})", True); fr[:34] *= .5; fr[:34] += (200 - fr[:34]) * m
        wr.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    if isinstance(src, tuple): proc.kill()
wr.stdin.close(); print("encode", wr.wait(), OUT, flush=True)
