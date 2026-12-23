"""v2 (23 Dec): the new dam reveal and the 2 green clips; only "picture in" and "picture back" change, the rest stays v1.
Flashback switch as layers for Premiere (user, 22 Dec: "Can we not have it as a transition overlay?").
  python -I switch_layers_v2.py lines <in-long|in-short|back> <out.mov>      the tape lines, transparent: for any cut
  python -I switch_layers_v2.py picture <in|back> <out.mp4> <question.mov>   Flashback 1: the film winding (opaque) + the farm question, its own layer
The counter (icon + year) is an HTML page: hf-veerappan/build_switch_counter_v1.py. Timing: switch_timeline.py. Run with low priority; 2 threads each.
"""
import math, os, subprocess, sys
import cv2, numpy as np
cv2.setNumThreads(2); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import switch_timeline as TL  # noqa: E402
W, H = 1920, 1080; FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"
V = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/"; B = V + "Blender/"; FB = B + "Flashback 1 v2/"; G1 = V + "Graphics/Flashback 1 v2/Full graphics/"
SRC = dict(i09=B + "CH01_I09_farm_night_v1/CH01_I09_farm_night_plate_v1.mp4", i08=B + "CH01_I08_talavadi_v1/CH01_I08_talavadi_plate_v1.mp4", i05=B + "CH01_I05_city_night_v1/CH01_I05_city_night_plate_v1.mp4",
           i04=B + "CH01_I04_night_drive_v1/CH01_I04_night_drive_plate_v1.mp4", i02=B + "CH01_I02_farm_from_above_v1/CH01_I02_farm_from_above_plate_v1.mp4",
           s01=FB + "FB1_S01_dam-reveal_v5.mp4", s02=FB + "FB1_S02_forest_push_twotone_v1.mp4", s04=FB + "FB1_S04_kaveri_gorge_twotone_v1.mp4", s05=FB + "FB1_S05_village_anim_v3.mp4", s6a=FB + "FB1_S06a_elephants_anim_v3.mp4",
           s06=FB + "FB1_S06_hideout_v4_anim.mp4", s07=FB + "FB1_S07_tusks_anim_v3.mp4", s08=FB + "FB1_S08_checkpost_anim_v2.mp4", s09=G1 + "FB1_S09_killings-map_plate_v3.mp4")
QUESTION = V + "Graphics/CH01 final v2/Overlays v3/CH01_I09_farm-question_v3.mov"; PLACES = G1 + "FB1_S09_killings-map_places_v4.mov"
yy = np.arange(H, dtype=np.float32); XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), yy); BARS = ((.021, 44), (.033, 26), (.013, 70)); TINT = np.array([.98, 1, .94], np.float32)


def bars(a, t, d):
    out, dx = np.zeros(H, np.float32), np.zeros(H, np.float32)
    for k, (sp, hh) in enumerate(BARS):
        c = ((k * .37 + d * t * sp) % 1.25 - .12) * H; b = np.exp(-((yy - c) / (hh * .55)) ** 2) * (a if k else a ** .5)
        out = np.maximum(out, b); dx += b * (34 if k != 2 else 70) * np.sin((yy - c) / hh * 2.2 + k)
    return out, dx


def lines(a, t, d):
    """the white streaks as one see-through picture: BGRA, straight alpha"""
    if a <= 0: return np.zeros((H, W, 4), np.uint8)
    r = np.random.default_rng(9000 + t); b, _ = bars(a, t, d); n = lambda w: cv2.blur(r.normal(0, 1, (H, W)).astype(np.float32), (w, 1))
    v = np.clip(n(47) * 6, 0, 1.6) * b[:, None] ** 1.3 * 120 + (r.random((H, 1)) < .012 * a) * np.clip(n(121) * 12, 0, 1) * 80 * a
    im = np.empty((H, W, 4), np.uint8); im[..., :3] = (TINT * 238).astype(np.uint8); im[..., 3] = np.clip(v / 238 * 255, 0, 255).astype(np.uint8); return im


def bend(a, t, d):
    r = np.random.default_rng(5000 + t); _, dx = bars(a, t, d); dx = dx + cv2.GaussianBlur(np.repeat(r.normal(0, 1, (H, 1)).astype(np.float32), 3, 1), (0, 0), 5)[:, 1] * 9 * a
    return lambda im, edge: cv2.remap(im, XX + dx[:, None], YY + math.sin(t * 2.4) * 2.2 * a, cv2.INTER_LINEAR, borderMode=edge)


def soften(im, a):
    im = im.astype(np.float32); y = im @ np.array([.114, .587, .299], np.float32); c = cv2.blur(im - y[..., None], (max(3, int(17 * a)) | 1, 1))
    return np.clip(y[..., None] * (1 + .10 * a) + c * (1 - .38 * a), 0, 255)                # softer, paler colour, the same blacks


def grab(path, frames, px="bgra"):
    """some frames of a clip, 8 bit (a see-through MOV: BGRA, straight alpha). Always read as bt709, as Premiere shows it: cv2 reads our
    MP4s as bt601 and the map turned greener at the freeze (22 Dec)."""
    fs = sorted(set(frames)); f0 = fs[0]; n = fs[-1] - f0 + 1; out = {}; ch = len(px[:4].rstrip("24")); size = W * H * ch
    p = subprocess.Popen([FF, "-v", "error", "-threads", "1", "-ss", f"{max(0, (f0 - .5) / 24):.4f}", "-i", path, "-frames:v", str(n), "-vf", f"scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format={px}", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=size)
    for i in range(n):
        b = p.stdout.read(size); assert len(b) == size, (path, i)
        if f0 + i in fs: out[f0 + i] = np.frombuffer(b, np.uint8).reshape(H, W, ch)
    p.stdout.close(); p.wait(); return out


def pm(a): a = a.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a            # premultiplied


def clips(frames):
    """the plates' frames, each file opened once"""
    out = {}
    for s in {s for s, _ in frames}: out.update({(s, i): im for i, im in grab(SRC[s], [f for k, f in frames if k == s], "bgr24").items()})
    return out


def writer(path, alpha):
    """accurate_rnd matters: without it blue and red come out 1.5 of 255 lower and the join to the plate jumps (22 Dec)"""
    tag = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    enc = (["-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuva444p10le,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "prores_ks", "-profile:v", "4444", "-alpha_bits", "8", "-qscale:v", "6", "-vendor", "apl0"] if alpha else
           ["-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "12", "-preset", "medium"])
    return subprocess.Popen([FF, "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgra" if alpha else "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-"] + enc + ["-threads", "2"] + tag + [path], stdin=subprocess.PIPE)


def do_lines(kind, out):
    way = "back" if kind == "back" else "in"; T = TL.get(1 if kind != "in-short" else 2, way); e = writer(out, True)
    for i, f in enumerate(T): e.stdin.write(lines(f["a"], TL.PHASE[way] + i, -1 if f["icon"] == "rew" else 1).tobytes())
    e.stdin.close(); assert e.wait() == 0; print(os.path.basename(out), len(T), "frames")


def do_picture(way, out, qout):
    T = TL.get(1, way); need = [f["src"] for f in T]; P = clips(need); Q = grab(QUESTION, [i for s, i in need if s == "i09"])
    S = grab(PLACES, [i for s, i in need if s == "s09"]) if way == "back" else {}; e, q = writer(out, False), writer(qout, True); prev = pq = None; none = np.zeros((H, W, 4), np.float32)
    for i, f in enumerate(T):
        s, k = f["src"]; im = P[(s, k)].astype(np.float32); a = f["a"]; t = TL.PHASE[way] + i; d = -1 if f["icon"] == "rew" else 1; w = pm(Q[k]) if s == "i09" else none
        if s == "s09" and k in S: x = pm(S[k]); im = im * (1 - x[..., 3:] / 255) + x[..., :3]            # the map keeps its places until it is gone
        if a > .5 and prev is not None: im = im * .72 + prev * .28; w = w * .72 + pq * .28
        prev, pq = im, w
        if a > 0: g = bend(a, t, d); im = soften(g(im, cv2.BORDER_REFLECT), a); w = g(w, cv2.BORDER_CONSTANT)
        e.stdin.write(np.clip(im + .5, 0, 255).astype(np.uint8).tobytes()); al = w[..., 3:]
        o = w.copy(); o[..., :3] = np.where(al > .5, w[..., :3] * 255 / np.maximum(al, .5), 0); q.stdin.write(np.clip(o + .5, 0, 255).astype(np.uint8).tobytes())
    for x in (e, q): x.stdin.close(); assert x.wait() == 0
    print(os.path.basename(out), len(T), "frames")


if __name__ == "__main__":
    do_lines(*sys.argv[2:4]) if sys.argv[1] == "lines" else do_picture(*sys.argv[2:5])
