"""CH12 S08, the shooting, version 2 (PC, 27 Dec 2026): the lorry stands along the road, its back to the ambulance (user, 27 Dec 15:14); for the layers of flash_police_layers_v2.py. In place B the flash of man 3 is only half as strong: he kneels close to the lens and it turned him pink. User, 25 Dec: "all black but lets show some gun flashes so it looks more intense and chaotic"; 27 Dec: cops, no faces, flashes in Veerappan's red. Black, the clock runs, and each red flash shows the policemen for 1 or 2 frames. The place of the camera changes in the dark.
Fair to both stories: the first flash comes after the words "And the police fired back" (T1). No flash from the van, nobody is hit in the picture.
2 steps, the same file:  blender -b --factory-startup --python flash_police_mix_v1.py -- <layers folder> <work folder>        (mixes the light layers of flash_police_layers_v1.py, look AgX)
                         python flash_police_mix_v1.py <work folder> <van lights on .png> <out.mp4>                             (clock, 2 typed lines, film)
Safe for the eyes: pixels that go bright or red and dark again more than 3 times in any second must cover less than a quarter of the picture; measured in step 1, over the limit = it stops"""
import sys, os, json, random, math
import numpy as np
FPS, LEN = 24, 43.0; T0, T1 = (float(x) for x in os.environ.get("TIMES", "2.4,4.0").split(",")); N = int(LEN * FPS)      # T0 = the headlights go out (on "fired"), T1 = the first red flash (on "And the police fired back"): from the recording, TIMES=2.1,3.6
def plan():
    """frame -> (camera, {(man, star): strength})"""
    rn = random.Random(1810); ev = {}; star = {}
    def shot(cam, t, i, s=1.0):
        f = int(round((t + T1 - 4.0) * FPS)); star[i] = 1 - star.get(i, 1); key = (i, star[i])
        for g, k in ((f, 1.0), (f + 1, .20)):
            c, d = ev.setdefault(g, [cam, {}]); assert c == cam, ("2 cameras in frame", g); d[key] = max(d.get(key, 0), s * k)
    def burst(cam, t, i, n, gap, s=1.0): [shot(cam, t + k * gap + rn.uniform(-.012, .012), i, s * rn.uniform(.72, 1)) for k in range(n)]
    for i, dt, n, gap in ((0, 0, 4, .168), (3, .06, 3, .21), (2, .22, 3, .168), (1, .55, 2, .168), (4, .62, 3, .168)): burst("A", 4.0 + dt, i, n, gap)      # everybody at once, near and far
    burst("B", 5.42, 3, 2, .36); burst("B", 6.02, 4, 1, .3)
    for i, t, n, gap in ((1, 6.36, 3, .168), (4, 6.50, 4, .168), (0, 6.80, 2, .21), (2, 7.02, 2, .168)): burst("A", t, i, n, gap)
    burst("C", 7.62, 1, 1, .3); burst("C", 7.96, 0, 1, .3); burst("C", 8.36, 1, 1, .3)
    for i, t, n, gap in ((3, 8.95, 4, .168), (0, 9.02, 3, .168), (4, 9.30, 2, .21), (2, 9.52, 3, .168), (1, 9.74, 2, .168)): burst("A", t, i, n, gap)
    burst("B", 10.28, 2, 1, .3); burst("B", 10.66, 3, 1, .3); burst("C", 11.10, 0, 1, .3); burst("C", 11.52, 1, 1, .3)
    for i, t, n, gap, s in ((4, 11.95, 2, .21, .9), (0, 12.25, 1, .2, .9), (2, 12.7, 1, .2, .8), (4, 13.1, 1, .2, .55)): burst("A", t, i, n, gap, s)
    return ev
if __name__ == "__main__" and "bpy" in sys.modules or (__name__ == "__main__" and os.path.basename(sys.executable).lower().startswith("blender")):
    import bpy, OpenImageIO as oiio, PyOpenColorIO as O
    LD, WK = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(WK, exist_ok=True); cfg = O.Config.CreateFromFile(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "colormanagement", "config.ocio"));
    dv = O.LegacyViewingPipeline(); d = O.DisplayViewTransform(src="Linear Rec.709", display="sRGB", view="AgX"); dv.setDisplayViewTransform(d); dv.setLooksOverrideEnabled(True); dv.setLooksOverride("AgX - Medium High Contrast"); cpu = dv.getProcessor(cfg, cfg.getCurrentContext()).getDefaultCPUProcessor()
    def load(n): b = oiio.ImageBuf(f"{LD}/{n}.exr"); return np.ascontiguousarray(b.get_pixels(oiio.FLOAT)[..., :3], np.float32)
    LY = {}; ev = plan(); small = np.zeros((N, 180, 320, 3), np.float32); SKYW = (.70, .22)
    def layer(n):
        if n not in LY: LY[n] = load(n)
        return LY[n]
    for f, (cam, e) in sorted(ev.items()):
        s = max(e.values()); lin = layer(f"{cam}_sky") * (SKYW[0] if s > .3 else SKYW[1]); GAIN = {"A": 1.0, "B": .80, "C": .80}[cam]
        for (i, st), k in e.items(): lin = lin + layer(f"{cam}_{i}_{st}") * k * GAIN * {("B", 3): .5}.get((cam, i), 1.0)
        im = np.ascontiguousarray(lin * 2 ** .9, np.float32); cpu.apply(O.PackedImageDesc(im, im.shape[1], im.shape[0], 3)); im = np.clip(im, 0, 1); b = oiio.ImageBuf(oiio.ImageSpec(im.shape[1], im.shape[0], 3, "uint16")); b.set_pixels(oiio.ROI(), im); b.write(f"{WK}/s_{f:04d}.png"); h = im[: im.shape[0] // 180 * 180, : im.shape[1] // 320 * 320].reshape(180, im.shape[0] // 180, 320, im.shape[1] // 320, 3).mean((1, 3)); small[f] = np.where(h <= .04045, h / 12.92, ((h + .055) / 1.055) ** 2.4)
    # ---- the eye check (WCAG 2.3.1): a flash = luminance up and down by 10% of white, or a change to and from a saturated red
    Y = small @ np.array([.2126, .7152, .0722], np.float32); red = (small[..., 0] / (small.sum(-1) + 1e-6) >= .8) & ((small[..., 0] - small[..., 1] - small[..., 2]) * 320 > 20); on = np.zeros_like(red)
    for f in range(1, N): on[f] = (Y[f] - Y[f - 1] >= .10) | (red[f] & ~red[f - 1])
    c = np.cumsum(on.astype(np.int16), 0); w = np.stack([c[f] - (c[f - FPS] if f >= FPS else 0) for f in range(N)]); area = (w > 3).mean((1, 2)); big = np.array([on[f].mean() for f in range(N)]); rises = [f for f in range(N) if big[f] > .25]; worst = max([sum(1 for r in rises if 0 <= r - q < FPS) for q in rises] or [0])
    rep = dict(events=len(ev), flashes_over_a_quarter=len(rises), most_of_those_in_a_second=int(worst), area_over_3_a_second=float(area.max()), at=int(area.argmax())); print("[mix]", rep, flush=True); json.dump(dict(rep, frames=sorted(ev)), open(f"{WK}/plan.json", "w"))
    if worst > 3 or area.max() >= .25: raise SystemExit("too much flicker for the eyes")
elif __name__ == "__main__":
    import subprocess, cv2
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    WK, VAN, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "..", "..", "_kit", "look-v1", "fonts"); font = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s); CB, SE = "CourierPrime-Bold.ttf", "SpecialElite-Regular.ttf"
    def text(cx, y, t, f, col, space=0.0, glow=False):
        w = [f.getlength(c) + space for c in t]; x = cx - (sum(w) - space) / 2; m = Image.new("L", (1920, 1080)); d = ImageDraw.Draw(m)
        for c, k in zip(t, w): d.text((x, y), c, font=f, fill=255); x += k
        a = np.asarray(m, np.float32)[..., None] / 255; g = np.zeros_like(a)
        if glow: g = np.asarray(m.filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255 * (.55 + .5 * np.random.default_rng(1).random(a.shape).astype(np.float32))
        ys, xs = np.nonzero((a[..., 0] > 0) | (g[..., 0] > .002)); b = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); return a[b], np.array(col, np.float32), g[b] * np.array([246, 140, 40], np.float32), b
    def put(im, L, al=1.0): a, c, g, b = L; im[b] = (im[b] + g * al) * (1 - a * al) + c * a * al; return im
    CLK = [text(1764, 59, f"{10 + (50 + m) // 60}.{(50 + m) % 60:02d} PM", font(CB, 30), (255, 206, 138), 3, True) for m in range(21)]; TWO = [] if os.environ.get("LINES", "1") == "0" else [text(cx, y, s, font(n, z), c, sp) for cx, k, v in ((500, "THE POLICE CHIEF", "The gang fired first."), (1420, "THE OFFICER IN THE VAN", "The grenade came first.")) for y, s, n, z, c, sp in ((500, k, CB, 27, (165, 170, 163), 4), (546, v, SE, 50, (242, 240, 233), 0))]
    van = np.asarray(Image.open(VAN).convert("RGB").resize((1920, 1080), Image.LANCZOS), np.float32); FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,noise=c0s=5:c0f=t+u,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-movflags", "+faststart", "-threads", "6", OUT], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; q = f"{WK}/s_{i:04d}.png"
        if t < T0: im = van.copy()
        else: im = cv2.resize(cv2.imread(q, -1)[..., ::-1].astype(np.float32) / 257, (1920, 1080), interpolation=cv2.INTER_CUBIC) if os.path.exists(q) else np.zeros((1080, 1920, 3), np.float32); im = put(im, CLK[min(20, max(0, int((t - T1) / 12.0 * 21)))])
        al = min(1, max(0, (t - 19.5) / .9)) * min(1, max(0, (LEN - .6 - t) / .6))
        if al > 0:
            for L in TWO: im = put(im, L, al)
        p.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); print("encode", p.wait(), OUT, N, "frames")
