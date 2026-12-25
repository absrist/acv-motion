"""INTRO_S08: the film's title sinks into the forest (user, 25 Dec: "the title should slowly immerse in the forest and it should fade out").
A TEMPLATE: any words can go in, nothing else has to change.
  python -I build_intro_s08_title_v2.py <out.mp4 or .png> [--title VEERAPPAN or "WHAT THE|FOREST HID"] [--sub "THE MAN THE FOREST HID"] [--head 2] [--at 6.5,9,11] [--percent 50] [--from frame --to frame] [--mode full|clean|layer]
  full = the finished picture. clean = the same forest and the same move, without the title. layer = only the title and its light, see-through (.mov): lay it straight on top of "clean" in Premiere.
  The land data (pos_4k.npy, nrm_4k.npy, plate.png) is on S:, made once with build_intro_s08_land_data_v1.py.
How it works: the land is our real 3D map (kidnap/plates_v2/K05_home_night.blend). From it come 2 pictures: where every tree and hill stands (pos), and which way it faces (nrm).
The letters are a sheet of light hanging over that land. It lights the trees around it, then moves away from us, so the hills and the trees in front cover it, the nearest ones first.
"""
import argparse, os, subprocess, sys, numpy as np, torch, cv2
from PIL import Image, ImageDraw, ImageFont
CY = 516                                                                     # the height of the name in the picture: clear of the farm's lamp above it
ap = argparse.ArgumentParser(); A = ap.add_argument
A("out"); A("--title", default="VEERAPPAN"); A("--sub", default="THE MAN THE FOREST HID"); A("--head", type=float, default=2.0); A("--hold", type=float, default=3.6); A("--sink", type=float, default=7.5)
A("--from", dest="fr", type=int, default=0); A("--to", type=int, default=0); A("--mode", default="full"); A("--at", default=""); A("--percent", type=int, default=100); A("--data", default="S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Graphics/Cold open v1/Title v1/land data"); A("--width", type=int, default=1440); A("--light", type=float, default=1.0)
a = ap.parse_args(); dev = "cuda"; torch.set_grad_enabled(False)
FF = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/bin/ffmpeg.exe"; FONT = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-veerappan/ch01-blender/assets/fonts/"
W, H, FPS = 1920, 1080, 24
# ---- times (s): forest, the letters light up, hold, sink, forest alone, dark
T_IN = a.head; T_UP = T_IN + 2.4; T_SINK = T_UP + a.hold; T_GONE = T_SINK + a.sink; T_DARK = T_GONE + 1.3; T_END = T_DARK + 2.2; N = round(T_END * FPS)
ease = lambda x: x * x * x * (x * (6 * x - 15) + 10)
def ramp(t, p, q): return float(ease(np.clip((t - p) / (q - p), 0, 1)))
# ---- the land
C = torch.tensor([-3.825505256652832, -4.94804048538208, 6.432344436645508], device=dev)
R = torch.tensor([[0.8191521167755127, 0.46984627842903137, -0.3289898931980133], [-0.5735764503479004, 0.6710100173950195, -0.46984627842903137], [0.0, 0.5735763907432556, 0.8191519975662231]], device=dev)
pos4 = torch.from_numpy(np.load(os.path.join(a.data, "pos_4k.npy"))).to(dev); rel = pos4 - C; z4 = -(rel @ R[:, 2])                      # depth of every tree top, 3840 x 2160
pool = lambda x: torch.nn.functional.avg_pool2d(x[None, None] if x.ndim == 2 else x.permute(2, 0, 1)[None], 2)[0]
P = pos4[::2, ::2]; Nn = torch.from_numpy(np.load(os.path.join(a.data, "nrm_4k.npy"))[::2, ::2].copy()).to(dev); Nn = Nn / Nn.norm(dim=2, keepdim=True).clamp(min=1e-4); del pos4, rel
plate = torch.from_numpy(cv2.cvtColor(cv2.imread(os.path.join(a.data, "plate.png")), cv2.COLOR_BGR2RGB)).to(dev).float() / 255; plate = plate ** 2.2      # linear light
def gauss(x, s):                                                       # x: H,W or H,W,C
    c = x[None, None] if x.ndim == 2 else x.permute(2, 0, 1)[None]; k = max(1, int(s / 4)); h, w = c.shape[-2:]
    if k > 1: c = torch.nn.functional.interpolate(c, scale_factor=1 / k, mode="area", recompute_scale_factor=False)
    s2 = s / k; r = int(3 * s2 + 1); g = torch.exp(-torch.arange(-r, r + 1, device=dev).float() ** 2 / (2 * s2 * s2)); g = g / g.sum(); n = c.shape[1]
    c = torch.nn.functional.conv2d(torch.nn.functional.pad(c, (r, r, 0, 0), mode="replicate"), g.view(1, 1, 1, -1).expand(n, 1, 1, -1), groups=n); c = torch.nn.functional.conv2d(torch.nn.functional.pad(c, (0, 0, r, r), mode="replicate"), g.view(1, 1, -1, 1).expand(n, 1, -1, 1), groups=n)
    if k > 1: c = torch.nn.functional.interpolate(c, size=(h, w), mode="bilinear", align_corners=False)
    return c[0, 0] if x.ndim == 2 else c[0].permute(1, 2, 0)
P4 = torch.nn.functional.avg_pool2d(P.permute(2, 0, 1)[None], 4)[0].permute(1, 2, 0)
lum = plate @ torch.tensor([.2126, .7152, .0722], device=dev)
tex = (lum / gauss(lum, 9).clamp(min=1e-4)).clamp(.15, 3.2)                      # each tree against its neighbours: keeps the speckle when we light it
base = gauss(plate, 26); base = base / (base @ torch.tensor([.2126, .7152, .0722], device=dev)).clamp(min=1e-5)[..., None]; green = torch.tensor([.62, 1.10, .66], device=dev)
albedo = (0.35 * base.clamp(0, 3) + .65 * green) * tex[..., None]
# ---- the letters, drawn at double size
def words(s, font, size, cy, track, width=None):
    S = 2
    while True:
        f = ImageFont.truetype(FONT + font, size * S); adv = [f.getlength(c) + track * S for c in s]; tot = sum(adv) - track * S
        if width is None or tot <= width * S: break
        size -= 2
    im = Image.new("L", (W * S, H * S)); d = ImageDraw.Draw(im); x = (W * S - tot) / 2; asc = f.getbbox("H", anchor="ls"); y = cy * S - (asc[1] + asc[3]) / 2
    for c, k in zip(s, adv): d.text((x, y), c, 255, f, anchor="ls"); x += k
    return torch.from_numpy(np.asarray(im, np.float32) / 255).to(dev), size
lines = a.title.upper().split("|"); size = 236 if len(lines) == 1 else 172                          # "FIRST LINE|SECOND LINE" makes 2 lines
for l in lines: size = min(size, words(l, "SpecialElite-Regular.ttf", size, CY, 6, a.width)[1])
gap_y = size * 1.02; name4 = sum(words(l, "SpecialElite-Regular.ttf", size, CY + (k - (len(lines) - 1) / 2) * gap_y, 6)[0] for k, l in enumerate(lines)).clamp(0, 1)
sub4 = words(a.sub, "CourierPrime-Bold.ttf", 31, CY + (len(lines) - 1) / 2 * gap_y + size * .5 + 82, 13, 1300)[0] if a.sub.strip() else torch.zeros_like(name4)
print("letters", size, "px,", N, "frames,", round(N / FPS, 1), "s")
low = gauss(z4, 16); hp = z4 - low; leafy = lambda s, k: (lambda n: n / n.std())(gauss(torch.randn(H * 2, W * 2, generator=torch.Generator(device=dev).manual_seed(k), device=dev), s))
zz = low + hp * 3.0 + leafy(1.6, 3) * .024 + leafy(3.4, 4) * .030 + leafy(9, 5) * .020; hole = (hp / hp.std() * .5 + .5).clamp(0, 1.6); hole = pool(hole)[0]                             # zz: the land with taller trees; hole: the gaps between the tree tops
def moved(m, sc, dy):                                                   # the sheet gets a little smaller and lower as it goes down
    sc, dy = float(sc), float(dy); th = torch.tensor([[[1 / sc, 0, 0], [0, 1 / sc, 0]]], device=dev, dtype=torch.float32); cy = (CY * 2) / (H * 2) * 2 - 1; th[0, 1, 2] = cy - (cy + dy / H * 2) / sc
    return torch.nn.functional.grid_sample(m[None, None], torch.nn.functional.affine_grid(th, (1, 1, H * 2, W * 2), align_corners=False), mode="bilinear", align_corners=False)[0, 0]
# how deep the sheet has to be so that this share of the name is covered: so any title, long or short, goes down at the same even pace
end4 = moved(name4, .955, 22); zs = torch.sort(zz[end4 > .5])[0]; zn = torch.sort(zz[name4 > .5])[0]; q = lambda s, v: float(s[min(len(s) - 1, max(0, int(v * (len(s) - 1))))])
D0 = q(torch.sort(zz[(sub4 > .5) | (name4 > .5)])[0], 0) - .10; TOP = q(zs, 1) + .06; print("the sheet goes from", round(D0, 2), "to", round(TOP, 2))
def depth(u):                                                            # u 0..1 over the sinking: first down to the trees, then through them
    k = .16
    if u < k: s = u / k; return D0 + (q(zn, .0005) - D0) * (s * (2 - s) * .5 + s * .5)
    v = (u - k) / (1 - k); c = .0005 + .9995 * (v * v * (3 - 2 * v) * .55 + v * .45); return min(q(zs, c) if v > .5 else (1 - 2 * v) * q(zn, c) + 2 * v * q(zs, c), TOP) if v < .985 else q(zs, .999) + (TOP - q(zs, .999)) * (v - .985) / .015
yy, xx = torch.meshgrid(torch.arange(H, device=dev).float(), torch.arange(W, device=dev).float(), indexing="ij"); tan = 36 / 32 / 2
def ray(px, py): return R @ torch.stack([(px / W * 2 - 1) * tan, -(py / H * 2 - 1) * tan * H / W, -torch.ones_like(px)])      # per unit of depth
paper = (1 + .045 * (lambda n: n / n.std())(gauss(torch.randn(H, W, generator=torch.Generator(device=dev).manual_seed(9), device=dev), 3)) + .05 * (lambda n: n / n.std())(gauss(torch.randn(H, W, generator=torch.Generator(device=dev).manual_seed(10), device=dev), 60))).clamp(.6, 1.25)        # worn type, not a flat sign
rng = torch.Generator(device=dev); rng.manual_seed(7)
def soft_noise(s, seed):
    g = torch.Generator(device=dev); g.manual_seed(seed); n = gauss(torch.randn(H, W * 2, generator=g, device=dev), s); return n / n.std()
m1, m2 = soft_noise(70, 1), soft_noise(28, 2)
OFF = torch.tensor([0.949, 0.941, 0.914], device=dev) ** 2.2; WARM = torch.tensor([1.0, .90, .72], device=dev); lamp = torch.exp(-((xx - 425) ** 2 + (yy - 351) ** 2) / (2 * 46 ** 2))
def picture(i, bare=False):
    t = i / FPS; on = 0.0 if bare else ramp(t, T_IN, T_UP); on2 = 0.0 if bare else ramp(t, T_IN + 1.5, T_UP + .9); u = float(np.clip((t - T_SINK) / (T_GONE - T_SINK), 0, 1))
    D = depth(u); e = ease(u); sc = 1 - .045 * e; dy = 22 * e
    nm, sb = (moved(name4, sc, dy), moved(sub4, sc, dy)) if u > 0 else (name4, sub4)
    gap = zz - D; vis = torch.sigmoid(gap / .0060); shade = .10 + .90 * torch.clamp(gap / .20, 0, 1) ** .75                   # in front of the trees or behind them; darker close to them
    die = 1 - .97 * ramp(u, .60, .985); shade = shade * die                                                                              # the last pieces lose their light before they are covered
    Lm = pool(nm * vis * shade)[0]; Am = pool(nm * vis)[0] * min(1.0, die * 1.6); Ls = pool(sb * vis * shade)[0]; As = pool(sb * vis)[0]
    # light on the land: the visible part of the letters, as a few hundred small lamps
    full = pool(nm)[0]; step = 24; cell = torch.nn.functional.avg_pool2d((Lm * .92 + .08 * full * (1 - u))[None, None], step)[0, 0]; iy, ix = torch.nonzero(cell > .01, as_tuple=True)
    E = torch.zeros(H, W, device=dev)
    if len(iy) and on > 0:
        q = (C[:, None] + ray((ix.float() + .5) * step, (iy.float() + .5) * step) * D).T; w = cell[iy, ix]; w = w / 250
        G = torch.zeros(*P4.shape[:2], 4, device=dev)                                     # the light's direction and strength change slowly over the land: 1 point in 4 is enough, the trees' own shapes come from Nn
        for k in range(0, len(q), 64):
            v = q[k:k + 64][:, None, None] - P4[None]; d2 = (v * v).sum(-1) + .012; f = w[k:k + 64][:, None, None] / d2; G[..., :3] += (f / d2.sqrt())[..., None].mul(v).sum(0); G[..., 3] += f.sum(0)
        G = torch.nn.functional.interpolate(G.permute(2, 0, 1)[None], size=(H, W), mode="bicubic", align_corners=False)[0].permute(1, 2, 0); E = (.75 * (G[..., :3] * Nn).sum(-1) + .25 * G[..., 3]).clamp(min=0)
    col = plate + albedo * (E * on * a.light * .150)[..., None] * WARM
    # the last light, from under the trees
    under = pool(nm * torch.exp(-torch.clamp(-gap, min=0) / .085) * (1 - vis))[0]; leak = gauss(under, 4) * hole ** 2 * die; col = col + (leak * on * .085)[..., None] * torch.tensor([.62, 1.0, .60], device=dev)
    # mist between the letters and the hills, only where they give light
    off = int(t * 9); fog = (.55 + .25 * torch.roll(m1, -off, 1)[:, :W] + .18 * torch.roll(m2, -2 * off, 1)[:, :W]).clamp(0, 1.4)
    glow = gauss(Lm, 7) * .05 + gauss(Lm, 30) * .055 + gauss(Lm, 110) * .075 * (1 + .6 * u); col = col + (glow * fog * on)[..., None] * torch.tensor([.80, 1.0, .90], device=dev) * .42
    # the letters themselves
    dark = 1 - .50 * (gauss(Am, 12) * 1.2).clamp(0, 1) * on * (1 - Am) - .5 * (gauss(As, 12) * 2.2).clamp(0, 1) * on2 * (1 - ramp(t, T_SINK + .2, T_SINK + 1.9)); col = col * dark[..., None]
    br = (Lm / Am.clamp(min=.05) * on * die).clamp(0, 1); mixw = ((br / .45).clamp(0, 1) ** .8)[..., None]; ink = OFF * mixw + torch.tensor([.40, .92, .80], device=dev) * (1 - mixw)      # dim letters take the forest's green, bright ones are off-white
    col = torch.maximum(col, col * (1 - Am * on)[..., None] + ink * (Lm * on * .88 * paper)[..., None]);      # the letters are light: they never make the forest darker (no shadow of the name while it comes up or goes)
    k2 = on2 * (1 - ramp(t, T_SINK + .2, T_SINK + 1.9)); col = torch.maximum(col, col * (1 - .95 * As * k2)[..., None] + OFF * (.46 * Ls * k2)[..., None])
    # dark: the lamp at the farm goes last
    f1 = 1 - ramp(t, T_DARK, T_DARK + 1.5); f2 = 1 - ramp(t, T_DARK + .8, T_END - .15); col = col * (f1 + (f2 - f1) * lamp)[..., None]
    z = 1 + .034 * (i / (N - 1)); img = (col.clamp(0, 1) ** (1 / 2.2)).permute(2, 0, 1)[None]
    th = torch.tensor([[[1 / z, 0, 0], [0, 1 / z, (0.9 - 1) * (1 - 1 / z)]]], device=dev, dtype=torch.float32); img = torch.nn.functional.grid_sample(img, torch.nn.functional.affine_grid(th, (1, 3, H, W), align_corners=False), mode="bicubic", align_corners=False, padding_mode="border")[0].permute(1, 2, 0)
    return img.clamp(0, 1), f1
def frame(i):
    img, f1 = picture(i, a.mode == "clean")
    if a.mode == "layer":                                                   # the least see-through layer that turns "clean" into "full"
        B = picture(i, True)[0]; al = torch.where(img > B, (img - B) / (1 - B).clamp(min=1e-3), (B - img) / B.clamp(min=1e-3)).amax(2, keepdim=True).clamp(0, 1); F = torch.where(al > .002, (img - (1 - al) * B) / al.clamp(min=.002), torch.zeros_like(img)).clamp(0, 1)
        return (torch.cat([F, al], 2) * 65535).round().clamp(0, 65535).int().cpu().numpy().astype(np.uint16)
    rng.manual_seed(1000 + i); g = gauss(torch.randn(H, W, generator=rng, device=dev), .7); img = img + (g * .10 * .14 * (.35 + .65 * f1))[..., None]
    return (img.clamp(0, 1) * 255).round().byte().cpu().numpy()
if a.at:
    for t in a.at.split(","): cv2.imwrite(a.out.replace(".png", f"_{float(t):05.2f}.png"), frame(round(float(t) * FPS))[..., ::-1])
    sys.exit()
pc = a.percent; lay = a.mode == "layer"
VF = (f"scale={W * pc // 100}:{H * pc // 100}:" if pc < 100 else "scale=") + "out_color_matrix=bt709:out_range=tv,format=" + ("yuva444p10le" if lay else "yuv420p") + ",setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
CODEC = ["-c:v", "prores_ks", "-profile:v", "4444", "-q:v", "24", "-alpha_bits", "16"] if lay else ["-c:v", "libx264", "-crf", "14", "-tune", "grain", "-preset", "medium", "-movflags", "+faststart"]
p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba64le" if lay else "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", VF, *CODEC, "-threads", "6", a.out], stdin=subprocess.PIPE)
for i in range(a.fr, a.to or N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); print("encode", p.wait(), a.out)
