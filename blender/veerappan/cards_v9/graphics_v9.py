"""Version 9's graphics that are neither Blender scenes nor Remotion maps (PC, 2 Jan 2027; user's answers 67, 71, 78, 85 of 2 January). Each timed to the voice; picture = MP4, words that may move = see-through layer.
  PY graphics_v9.py calendar | camp | smoke | eyes        (from this folder)
calendar  IX, 46:42: 1 sheet, December 2002. 4 is lit, the days tick on, 8 is lit (10 s: lines 649, 650); from second 12 the evening of the 8th (line 652)
camp      IX, 44:34: Kamagere, the camp 6 km away as a zone (the exact place isn't known), 200 men
smoke     XII, 56:07: the road after the shooting with drifting gun smoke (behind the statements), 37 s
eyes      X, 49:26: the forest through his own eyes: sharp, a blink, blurred"""
import os, sys, json, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import kit as K
cv2.setNumThreads(4); S = os.environ.get("WORK", "C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/c9/gfx/"); os.makedirs(S, exist_ok=True); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/"; W, H = 1920, 1080
st = lambda t: (lambda u: u * u * (3 - 2 * u))(min(max(t, 0.), 1.))
TAG = ",setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
def enc(out, grain=6, crf=14): return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", f"scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p" + (f",noise=c0s={grain}:c0f=t+u" if grain else "") + TAG, "-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
def enca(out): return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "8", "-qscale:v", "9", "-vendor", "apl0", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
def zoomed(i, s, cx=.5, cy=.5):      # the picture (any size, 16:9) as 1920 x 1080, s times bigger round (cx, cy)
    h, w = i.shape[:2]; k = W / w * s; return cv2.warpAffine(i, np.float32([[k, 0, W * cx * (1 - s) + (k - 1) * .5], [0, k, H * cy * (1 - s) + (k - 1) * .5]]), (W, H), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def pages(D, out, dsf=2): os.environ["DSF"] = str(dsf); K.render(D, out); return {n: cv2.imread(f"{out}/{n}.png", cv2.IMREAD_UNCHANGED) for n in D}

def calendar():
    CW, CH, X0, Y0 = 142, 106, 196, 420
    CSS = f"""<style>#r {{ background: #0a1210; }} .sh {{ left:0; right:0; top:196px; bottom:0; background: radial-gradient(ellipse 70% 90% at 42% 30%, #2b3633 0%, #222c29 45%, #151d1b 100%); box-shadow: 0 -2px 0 rgba(160,170,165,.20); }}
.vg {{ inset:0; background: radial-gradient(ellipse 72% 80% at 46% 50%, rgba(0,0,0,0) 40%, rgba(2,6,5,.62) 100%); }} .mo {{ left:{X0}px; width:{7 * CW}px; top:300px; text-align:center; font:700 38px/1 "Courier Prime"; letter-spacing:.20em; color:#E5E3DC; }} .wk {{ top:374px; width:{CW}px; text-align:center; font:700 20px/1 "Courier Prime"; color:#7d8580; }}
.c {{ box-sizing:border-box; width:{CW - 10}px; height:{CH - 10}px; border-radius:4px; border:1.5px solid rgba(168,170,165,.13); font:700 27px/1 "Courier Prime"; color:#8b928d; padding:14px 0 0 15px; }} .c.p {{ background: rgba(140,112,48,.30); border-color: rgba(190,150,70,.26); color:#E5E3DC; }} .c.h {{ background: rgba(190,128,60,.42); border:2.5px solid #FFB35A; color:#FFD49A; box-shadow: 0 0 14px rgba(255,150,50,.55), inset 0 0 16px rgba(255,160,70,.28); text-shadow:0 0 8px rgba(255,160,60,.7); }}
.cd {{ width:520px; }} .cd .nm {{ font-size:40px; }} .cd .dt {{ font:700 25px/1 "Courier Prime"; letter-spacing:.09em; color:#FFD49A; text-shadow:0 0 8px rgba(255,150,50,.55); margin-bottom:12px; }} .off {{ opacity:.5; }}</style>"""
    wires = '<svg style="left:0;top:150px" width="1920" height="110">' + "".join(f'<circle cx="{x + 15}" cy="92" r="7" fill="#050907"/><path d="M{x} 14 C {x - 6} 2, {x + 2} -2, {x + 6} 14 C {x + 12} 40, {x + 14} 66, {x + 15} 90" fill="none" stroke="#8f9893" stroke-width="5" stroke-linecap="round"/><path d="M{x + 1} 14 C {x - 4} 4, {x + 2} 2, {x + 5} 16 C {x + 10} 40, {x + 12} 66, {x + 14} 88" fill="none" stroke="#d8dcd8" stroke-width="1.3" stroke-linecap="round" opacity=".7"/>' for x in range(18, 1920, 76)) + '</svg>'
    def cal(n): return CSS + '<div class="sh"></div>' + wires + '<div class="mo">DECEMBER 2002</div>' + "".join(f'<div class="wk" style="left:{X0 + i * CW - 5}px">{w}</div>' for i, w in enumerate("SMTWTFS")) + "".join(f'<div class="c {"h" if d == n else "p" if d < n else ""}" style="left:{X0 + (d - 1) % 7 * CW}px;top:{Y0 + (d - 1) // 7 * CH}px">{d}</div>' for d in range(1, 32)) + '<div class="vg"></div>' + K.date(f"{n} DECEMBER 2002", f"DAY {98 + n} / 106", back=False)
    def card(y, dt, ls, off=False): return f'<div class="box cd {"off" if off else ""}" style="left:1268px;top:{y}px"><div class="dt">{dt}</div><div class="nm" style="line-height:1.28">' + "<br>".join(ls) + '</div></div>'
    a, a0, b, c = card(392, "4 DECEMBER", ["His last prayer"]), card(392, "4 DECEMBER", ["His last prayer"], True), card(560, "8 DECEMBER", ["The 6th cassette"]), card(560, "8 DECEMBER", ["The 6th cassette", "In the evening,", "his body is found"])
    P = pages({"d4": cal(4), "d4a": cal(4) + a, "d5": cal(5) + a0, "d6": cal(6) + a0, "d7": cal(7) + a0, "d8": cal(8) + a0, "d8b": cal(8) + a0 + b, "d8c": cal(8) + a0 + c}, S + "cal"); P = {n: i[:, :, :3] for n, i in P.items()}
    T = [(0, "d4", .01), (1.35, "d4a", .45), (5.25, "d5", .12), (5.58, "d6", .12), (5.91, "d7", .12), (6.24, "d8", .18), (7.15, "d8b", .45), (13.15, "d8c", .45)]; N = 18 * 24; o = G + "CH09 v1/Full graphics"; os.makedirs(o, exist_ok=True); o += "/CH09_S07_calendar-december-2002_v1.mp4"; e = enc(o)
    for f in range(N):
        t = f / 24; i = max(j for j, q in enumerate(T) if q[0] <= t); z = st((t - T[i][0]) / T[i][2]); im = P[T[i][1]] if z >= 1 or not i else cv2.addWeighted(P[T[i][1]], z, P[T[i - 1][1]], 1 - z, 0); e.stdin.write(zoomed(im, 1 + .035 * t / 18, .46, .52).tobytes())
    e.stdin.close(); e.wait(); print("calendar", o)

def camp():
    SRC = S + "camp130.png"; J = json.load(open(SRC.replace(".png", ".json"))); kx, ky, _ = J["KAMAGERE"]; gx, gy, _ = J["GUNDAL"]; bg = cv2.imread(SRC)
    ax, ay = kx + 62, ky - 34; bx, by = gx - 138, gy + 12; mx, my = (ax + bx) / 2, (ay + by) / 2 - 62; mid = (ax + 2 * mx + bx) / 4, (ay + 2 * my + by) / 4; el = f'<ellipse cx="{gx - 6:.0f}" cy="{gy + 4:.0f}" rx="128" ry="45" ATTR/>'
    defs = '<defs><filter id="zg" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="9"/></filter><radialGradient id="zf"><stop offset="0" stop-color="#6FC9BB" stop-opacity=".40"/><stop offset=".65" stop-color="#397F78" stop-opacity=".30"/><stop offset="1" stop-color="#397F78" stop-opacity=".14"/></radialGradient></defs>'; svg = lambda b: f'<svg style="left:0;top:0" width="1920" height="1080">{defs}{b}</svg>'
    nb = 'font:30px/1 "Special Elite";color:#F2F0E9;white-space:pre'; box = lambda x, y, h: f'<div class="box" style="left:{x}px;top:{y}px;padding:11px 18px 9px">{h}</div>'; row = lambda s: f'<div class="rl" style="font-size:23px;color:#F2F0E9;margin-top:11px">{s}</div>'
    force = lambda rows: f'<div class="box" style="left:{gx + 118:.0f}px;top:{gy - 190:.0f}px;min-width:384px"><div class="nm">Task force camp</div>' + "".join(rows) + '</div>' + svg(f'<path d="M{gx + 74:.0f} {gy - 20:.0f} L{gx + 118:.0f} {gy - 62:.0f}" stroke="rgba(242,240,233,.75)" stroke-width="2"/>'); hid = lambda s: s.replace('color:#F2F0E9', 'color:transparent')
    R = [row("200 men"), row("Told within half an hour"), row("Wait for orders")]
    P = pages({"zone": svg(el.replace("ATTR", 'fill="#6FC9BB" opacity=".30" filter="url(#zg)"') + el.replace("ATTR", 'fill="url(#zf)" stroke="#9FE3D7" stroke-width="2" stroke-opacity=".6"')), "way": svg(f'<path d="M{ax} {ay} Q{mx} {my} {bx} {by}" fill="none" stroke="#FF982E" stroke-width="9" opacity=".28" filter="url(#zg)"/><path d="M{ax} {ay} Q{mx} {my} {bx} {by}" fill="none" stroke="#FFD69A" stroke-width="3.2" stroke-dasharray="2 13" stroke-linecap="round"/>'),
        "kam": f'<div class="pl" style="left:{kx - 10:.0f}px;top:{ky - 12:.0f}px"><div class="nm" style="font-size:20px;padding:0;width:20px;height:24px"></div></div>' + box(kx - 84, ky + 62, f"<div style='{nb}'>Kamagere</div>"), "km": box(mid[0] - 46, mid[1] - 64, f"<div style='{nb};font-size:34px;color:#FFD69A'>6 km</div>"), "f0": force([]), "f1": force(R[:1]), "f2": force(R[:2]), "f3": force(R)}, S + "camp", 1.25)
    def pre(i): a = i[:, :, 3:].astype(np.float32) / 255; return np.dstack([i[:, :, :3].astype(np.float32) * a, a * 255])
    P = {n: pre(i) for n, i in P.items()}; xx = np.arange(P["way"].shape[1], dtype=np.float32)[None, :, None] / 1.25
    N = 14 * 24; o = G + "CH09 v1/Maps"; os.makedirs(o, exist_ok=True); o += "/CH09_S03_map-camp-6-km_%s_v1."; ep, er, el_ = enc(o % "plate" + "mp4"), enca(o % "routes" + "mov"), enca(o % "places" + "mov"); BOX = [(.55, "f0"), (2.35, "f1"), (4.75, "f2"), (9.0, "f3")]
    def out(e, i, s): q = zoomed(i, s, .5, .5); a = np.maximum(q[:, :, 3:], 1e-3); e.stdin.write(np.clip(np.dstack([q[:, :, :3] * 255 / a, q[:, :, 3:]]) + .5, 0, 255).astype(np.uint8).tobytes())
    for f in range(N):
        t = f / 24; s = 1 + .05 * t / 14; ep.stdin.write(zoomed(bg, s, .5, .5).tobytes()); w = np.clip((ax - 20 + (bx - ax + 40) * st((t - 1.0) / 1.0) - xx) / 24, 0, 1); out(er, P["zone"] * st((t - .45) / .5) + P["way"] * w * (t > 1.0), s)
        i = P["kam"] * st((t - .05) / .35); ov = lambda a, b: b + a * (1 - b[:, :, 3:] / 255); i = ov(i, P["km"] * st((t - 1.25) / .4)); k = [j for j, q in enumerate(BOX) if q[0] <= t]
        if k: z = st((t - BOX[k[-1]][0]) / .4); new = P[BOX[k[-1]][1]]; i = ov(i, new * z if len(k) == 1 else new if z >= 1 else new * z + P[BOX[k[-2]][1]] * (1 - z))
        out(el_, i, s)
    for e in (ep, er, el_): e.stdin.close(); e.wait()
    print("camp", o % "plate")

def smoke():
    im = cv2.imread(G + "CH12 v1/CH12_S08_when-its-quiet_4K_v1.png"); im = im if im.shape[1] <= 2560 else cv2.resize(im, (2560, 1440), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); L = []
    def fbm(h, w, seed, base=3, octv=6, ax=1.0):
        r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.0; s = 0
        for i in range(octv): n = base * 2 ** i; g = r.random((max(2, int(n * ax)) + 3, n + 3)).astype(np.float32); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); s += a; a *= .55
        return o / s
    for (sd, sp, base, amp, yc, yh, xc, xw, col) in ((3, 26, 2, .62, .50, .26, .47, .50, (.50, .53, .52)), (7, -17, 3, .50, .60, .20, .55, .46, (.46, .50, .50)), (12, 44, 2, .42, .72, .22, .40, .70, (.34, .40, .41))):
        n = fbm(H, W * 2, sd, base, 6, .55); n = np.hstack([n, n[:, :4]]); wp = fbm(H, W * 2, sd + 50, 4, 3, .6) - .5; L.append((n, xx + W * .3 + wp[:, :W] * 260, yy + wp[:, W:W * 2] * 150, sp, np.exp(-((yy / H - yc) / yh) ** 2) * np.exp(-((xx / W - xc) / xw) ** 2) * amp, np.float32(col)[::-1]))
    N = 38 * 24; o = G + "CH12 v1/CH12_S08c_smoke-over-the-road_v1.mp4"; e = enc(o)
    from concurrent.futures import ThreadPoolExecutor
    def one(f):
        t = f / 24; x = zoomed(im, 1 + .11 * st(t / 38 * .96 + .02), .5, .56).astype(np.float32) / 255; k = 1.12 - .30 * t / 38
        for n, mx, my, sp, m, col in L: q = cv2.remap(n, (mx + sp * t) % (W * 2 - 2), np.clip(my - t * 5 % 1e9, 0, H - 1), cv2.INTER_LINEAR); al = (np.clip((q - .47) * 3.6, 0, 1) ** 1.25 * m * k)[..., None]; x = x * (1 - al) + col * al * .74
        return np.clip(x * 255 + .5, 0, 255).astype(np.uint8).tobytes()
    with ThreadPoolExecutor(6) as ex:
        for a in range(0, N, 24): [e.stdin.write(b) for b in ex.map(one, range(a, min(N, a + 24)))]
    e.stdin.close(); e.wait(); print("smoke", o)

def eyes():
    CLIP, F0, N = G + "CH10 v1/CH10_S03_edge-of-the-forest_v1.mp4", 200, 192; p = subprocess.run([FF, "-v", "error", "-ss", str(F0 / 24), "-i", CLIP, "-frames:v", str(N), "-vf", f"scale={W}:{H}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+accurate_rnd,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout; A = np.frombuffer(p, np.uint8).reshape(-1, H, W, 3); N = len(A); print(N, "pictures")
    def key(f, K_):
        for (a, x), (b, y) in zip(K_, K_[1:]):
            if a <= f <= b: return x + (y - x) * st((f - a) / max(1, b - a))
        return K_[0][1] if f < K_[0][0] else K_[-1][1]
    LID = [(0, 0), (66, 0), (72, 1), (75, 1), (86, .10), (92, 0), (112, .0), (118, .62), (128, .05), (168, .0), (174, .8), (184, .05), (N, .05)]; BAD = [(0, 0), (71, 0), (74, .72), (96, .80), (117, .84), (124, 1), (N, 1)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u = (xx / W - .5) * 2; v = yy / H; vig = np.clip(1 - .55 * np.clip((u * u * .75 + ((v - .5) * 2) ** 2 * .9) - .45, 0, 1), 0, 1)[..., None]
    def lids(a):
        if a <= 0: return np.ones((H, W, 1), np.float32)
        curve = .34 * (1 - np.abs(u) ** 2.2); top = .14 - curve - .24 * (1 - a) + a * (.40 + curve * .96); bot = .90 + curve * .45 + .22 * (1 - a) - a * (.36 + curve * .43); soft = .045 + .03 * (1 - a); m = np.clip((v - top) / soft + .5, 0, 1) * np.clip((bot - v) / soft + .5, 0, 1); return (m * m * (3 - 2 * m))[..., None].astype(np.float32)
    def see(im, b, f):
        x = im.astype(np.float32) / 255
        if b > 0:
            s = 1 + 15 * b * (1 + .06 * np.sin(f * .21)); x = cv2.GaussianBlur(x, (0, 0), s); gh = cv2.warpAffine(x, np.float32([[1, 0, 17 * b], [0, 1, -7 * b]]), (W, H), borderMode=cv2.BORDER_REFLECT); x = x * (1 - .36 * b) + gh * .36 * b; br = np.clip(x - .52, 0, 1) * 1.9; sm = cv2.resize(br, (W // 8, H // 8), interpolation=cv2.INTER_AREA); x = x + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 11), (W, H)) * np.float32([.80, .92, 1.0]) * .55 * b
            x = x * (1 - .34 * b) + np.float32([.60, .68, .71]) * .34 * b; g = x.mean(-1, keepdims=True); x = g + (x - g) * (1 - .35 * b); x = x * (1 - .5 * b + .5 * b * vig)
        return x
    o = G + "CH10 v1/CH10_S12_through-his-eyes_v1.mp4"; e = enc(o)
    for f in range(N): e.stdin.write(np.clip(see(A[f], key(f, BAD), f) * lids(key(f, LID)) * 255 + .5, 0, 255).astype(np.uint8).tobytes())
    e.stdin.close(); e.wait(); print("eyes", o)
if __name__ == "__main__": [globals()[n]() for n in sys.argv[1:]]
