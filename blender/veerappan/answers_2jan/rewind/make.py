"""Scene 7 (12:33 to 12:46): instead of the cassette the approved video-recorder rewind, 2000 -> 1992. Test clip with the user's voice.
  PY -I make.py      (about 1 minute; writes rewind_1080.mp4 and the 96 pictures of the switch as SWITCH_FB3_in_picture_v1.mp4)"""
import sys, os, math, subprocess
import numpy as np, cv2
V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/flashback/switch"; sys.path.insert(0, V)
import switch_timeline as TL, switch_layers_v2 as SL
cv2.setNumThreads(3); S = "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"; W, H = 1920, 1080; FF = SL.FF
T0, T1, TS = 753.0, 766.0, 758.5; N = round((T1 - T0) * 24); K = round((TS - T0) * 24); T = TL.get(3, "in"); assert len(T) == 96
PAGE, MAP = G + "CH02 v1/Pages/CH02_S11_number-6_page_v3.mp4", G + "CH03 v1/Maps/CH03_S01_ramapura-map_plate_v1.mp4"; PL, DA = MAP.replace("plate_v1.mp4", "places_v1.mov"), MAP.replace("plate_v1.mp4", "dates_v1.mov")
CNT, LIN = G + "Flashback switch/Flashback 2 to 7/SWITCH_FB3_in_counter_v1.mov", G + "Flashback switch/For any cut/SWITCH_tape-lines_rewind-short_v1.mov"
import urllib.parse, xml.etree.ElementTree as ET
FL = {os.path.basename(q): q for q in (urllib.parse.unquote(f.find("pathurl").text).replace("file://localhost/", "") for f in ET.parse("S:/ACViO/Veerappan - The Man The Forest Hid/08 Premiere Pro/Project Files/Veerappan_V8_timeline_v1.xml").getroot().iter("file") if f.find("pathurl") is not None)}; find = lambda n: FL[n]
CL = [(find("CH02_S08_walk-map_plate_v1.mp4"), 265), (find("CH02_S13_viewfinder_v1.mp4"), 246), (find("CH02_S12_bonfire_v3.mp4"), 206), (find("CH02_S07_statue_v1.mp4"), 305), (find("CH02_I05_city-night_31s_plate_v1.mp4"), 283), (find("CH02_S04_hut-outside_v1.mp4"), 362)]
L0 = 793 + K; MB = 20; back, p = [], float(L0)
for i in range(14): p -= 1.5 * 1.28 ** i; back.append(int(p))
print("page", 793, "..", L0, "back to", back[-1], flush=True)
page = SL.grab(PAGE, list(range(793, L0 + 1)) + back, "bgr24"); mp = SL.grab(MAP, list(range(0, N - K - 54 + 1 + MB)), "bgr24"); print("read", flush=True)
src = [("p", L0)] * 6 + [("p", b) for b in back]; SH = {}
for n, (path, f0) in enumerate(CL):
    fr = [f0 - 14 * i for i in range(4)]; g = SL.grab(path, fr, "bgr24"); SH.update({(n, k): v for k, v in g.items()}); src += [(n, k) for k in fr]
src += [("m", MB + int(70 * (1 - TL.ease(i / 9)))) for i in range(10)] + [("m", MB + i) for i in range(42)]; assert len(src) == 96
pick = lambda s: page[s[1]] if s[0] == "p" else mp[s[1]] if s[0] == "m" else SH[s]
over = lambda im, l: im * (1 - l[..., 3:].astype(np.float32) / 255) + l[..., :3].astype(np.float32) * (l[..., 3:].astype(np.float32) / 255)
cnt, lin = SL.grab(CNT, list(range(96))), SL.grab(LIN, list(range(96))); plc, dat = SL.grab(PL, list(range(0, N - K - 54 + 1 + MB))), SL.grab(DA, [24])[24]; print("layers", flush=True)
TD = round((762.5 - T0) * 24)      # the date comes with its line
def enc(path, size=None, crf=16): return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=%sout_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709" % (size or ""), "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-threads", "4", path], stdin=subprocess.PIPE)
out, pic = enc(S + "rewind/v_1080.mp4"), enc(S + "rewind/SWITCH_FB3_in_picture_v1.mp4", crf=12); prev = None
for f in range(N):
    i = f - K
    if i < 0: im = page[793 + f].astype(np.float32)
    elif i < 96:
        im = pick(src[i]).astype(np.float32); a = T[i]["a"]; t = TL.PHASE["in"] + i; d = -1 if T[i]["icon"] == "rew" else 1
        if a > .5 and prev is not None: im = im * .72 + prev * .28
        prev = im
        if a > 0: im = SL.soften(SL.bend(a, t, d)(im, cv2.BORDER_REFLECT), a)
        pic.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
    else: im = mp[i - 54 + MB].astype(np.float32)
    if i >= 54: im = over(im, plc[i - 54 + MB])
    if 0 <= i < 96:
        im = over(im, lin[i]); c = cnt[i].copy()
        if f > TD: c[..., 3] = (c[..., 3] * max(0, 1 - (f - TD) / 6)).astype(np.uint8)
        im = over(im, c)
    if f >= TD: l = dat.copy(); l[..., 3] = (l[..., 3] * min(1, (f - TD + 1) / 7)).astype(np.uint8); im = over(im, l)
    out.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes())
    if f in (100, 136, 150, 155, 160, 168, 176, 182, 190, 205, 226, 232, 260, 300): cv2.imwrite(S + "rewind/f_%03d.jpg" % f, np.clip(im, 0, 255).astype(np.uint8), [1, 90])
for x in (out, pic): x.stdin.close(); assert x.wait() == 0
snd = G + "Flashback switch/For any cut/Sound options/SWITCH_rewind-short_sound_option5_vcr_v1.wav"; off = int((TS - T0) * 1000)
subprocess.run([FF, "-v", "error", "-y", "-i", S + "rewind/v_1080.mp4", "-ss", str(T0), "-t", str(T1 - T0), "-i", S + "v10/voice.wav", "-i", snd, "-filter_complex", f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[v];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%s,adelay={off}|{off}[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.9[a]" % os.environ.get("VOL", "-9dB"), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", S + "rewind/rewind_1080.mp4"], check=True); print("done", N, "pictures", flush=True)
