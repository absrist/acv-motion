"""Small day clouds and mist over a rendered plate, with no new Blender frames (user, 2026-12-19: "for the forest
scenes, lets add some clouds, small foggy clouds for day time(If possible) without creating frames from blender again.
(you can use that overlays folder I said above)").

Source: the user's own Resource Boy packs on E:\\Overlays (royalty-free for commercial work, no credit needed; the files
may not be shared on their own, so they stay on E: and only rendered films carry them). Cloud Textures = PNG with
alpha; Fog Textures = JPG on black (use as screen / brightness-as-alpha).

  still(plate_png, out_png, clouds=[(file_no, x, y, width, opacity)], fog=(file_no, y_top, opacity) or None)
     a still with the clouds, their soft shadows on the ground (offset away from the sun) and an optional mist band.
  layer(out_dir, ...) writes each cloud and its shadow as its own PNG for HyperFrames, which drifts them slowly
     (a few px a second) so the plate's camera move and the clouds read as one shot.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

# the packs: E:\Overlays on the PC; on the Mac a copy of just the files it needs (scp from the PC, same subfolder names)
PACK = os.environ.get("ACV_OVERLAYS") or (r"E:/Overlays" if os.name == "nt" else os.path.expanduser("~/Documents/ACV-CLAUDE-Tools/overlays"))
CLOUDS = os.path.join(PACK, "Resource Boy - Cloud Textures")
FOG = os.path.join(PACK, "Resource Boy - Fog Textures")


def cloud_rgba(no, width, opacity=0.6, soften=2.6):
    im = Image.open(os.path.join(CLOUDS, f"{no:02d}.png")).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    im = im.crop(bb)
    h = int(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(soften))
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array([1.0, 0.99, 0.95])          # a touch warm, the sun is low
    a[..., 3] *= opacity
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shadow_of(cl, blur=16, strength=0.42):
    a = np.asarray(cl.getchannel("A")).astype(np.float32) / 255
    pad = blur * 3
    m = Image.fromarray((a * 255).astype(np.uint8)).resize((cl.width, int(cl.height * 0.7)))   # flattened on the ground
    canvas = Image.new("L", (cl.width + pad * 2, m.height + pad * 2)); canvas.paste(m, (pad, pad))
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    sh = np.zeros((canvas.height, canvas.width, 4), np.uint8)
    sh[..., :3] = (8, 18, 22)
    sh[..., 3] = (np.asarray(canvas).astype(np.float32) * strength).astype(np.uint8)
    return Image.fromarray(sh), pad


def still(plate_png, out_png, clouds, fog=None, sun_dir=(70, 110)):
    base = Image.open(plate_png).convert("RGBA")
    if fog:
        no, y_top, op = fog
        f = Image.open(os.path.join(FOG, f"{no:02d}.jpg")).convert("L")
        f = f.resize((base.width, int(f.height * base.width / f.width)), Image.LANCZOS)
        a = (np.asarray(f).astype(np.float32) / 255) ** 1.3 * op
        v = np.linspace(0, 1, f.height)[:, None]                       # feather top and bottom: no hard edge
        a *= np.clip(np.minimum(v / 0.22, (1 - v) / 0.35), 0, 1) ** 1.5
        mist = np.zeros((f.height, f.width, 4), np.uint8); mist[..., :3] = (232, 230, 220); mist[..., 3] = (a * 255).astype(np.uint8)
        base.alpha_composite(Image.fromarray(mist), (0, int(y_top)))
    for no, x, y, w, op in clouds:                     # shadows first, then the clouds above them
        cl = cloud_rgba(no, w, op); sh, pad = shadow_of(cl)
        base.alpha_composite(sh, (int(x + sun_dir[0] - pad), int(y + sun_dir[1] - pad)))
    for no, x, y, w, op in clouds:
        base.alpha_composite(cloud_rgba(no, w, op), (int(x), int(y)))
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    base.convert("RGB").save(out_png)
    return out_png


def layer(out_dir, clouds, sun_dir=(70, 110)):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for k, (no, x, y, w, op) in enumerate(clouds):
        cl = cloud_rgba(no, w, op); sh, pad = shadow_of(cl)
        cl.save(os.path.join(out_dir, f"cloud_{k}.png")); sh.save(os.path.join(out_dir, f"cloud_{k}_shadow.png"))
        out.append(dict(cloud=f"cloud_{k}.png", shadow=f"cloud_{k}_shadow.png", x=x, y=y,
                        sx=x + sun_dir[0] - pad, sy=y + sun_dir[1] - pad))
    return out
