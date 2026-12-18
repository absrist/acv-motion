"""Check renders of the Library's Megascans: real size, maps wired, normals the right way. Re-run after adding scans.

    blender -b --python megascans_check.py -- forest   <out_dir>   # models + grass on dry mud, 1920x1080
    blender -b --python megascans_check.py -- plants   <out_dir>   # the five grass pieces close up, back-lit
    blender -b --python megascans_check.py -- surfaces <out_dir>   # each surface on a 2 x 2 m patch, raking sun
    uv run --with pillow python3 megascans_check.py sheet <out_dir> # labelled sheet of the surface renders
"""
import math, os, sys

try:
    import bpy
except ImportError:
    bpy = None


def forest(out):
    ms.setup_cycles(128, (1920, 1080))
    bpy.context.scene.view_settings.exposure = -0.3
    print("SUN", ms.world_hdri(sun_azimuth=210), flush=True)
    bpy.ops.mesh.primitive_plane_add(size=80)
    ms.apply_surface(bpy.context.object, "Dry Mud Ground")
    picks = [("Fallen Tree", (-1.2, 0.4), 15, 0.03), ("Forest Boulder", (2.9, 2.4), 30, 0.05),
             ("Forest Rock", (-0.3, 3.6), 110, 0.04), ("Tree Stump", (0.9, 8.0), 200, 0.12)]
    for name, xy, rz, sink in picks:
        ob = ms.add_model(name, xy, rot_z=rz, sink=sink)
        i = ms.info(name)
        print("SIZE", name, [round(v, 2) for v in ob.dimensions], "| json", i.get("length"), i.get("width"),
              i.get("height"), flush=True)
    avoid = [(-2.2, 0.13, 0.6), (-1.2, 0.4, 0.7), (-0.2, 0.67, 0.6), (2.9, 2.4, 0.8), (-0.3, 3.6, 0.75),
             (0.9, 8.0, 2.0)]
    ms.scatter("Dry Grass", 500, (-6, -2.5, 7, 12), variants="AAABBBCCDE", scale=(0.9, 1.5), seed=7, avoid=avoid)
    ms.camera((0.2, -4.2, 1.15), (0.3, 3.0, 0.45), lens=28, fstop=8)
    bpy.context.scene.render.filepath = os.path.join(out, "forest.png")
    bpy.ops.render.render(write_still=True)


def plants(out):
    """The five grass pieces side by side, close, back-lit: checks the cut-out edges and the light through the blades."""
    ms.setup_cycles(128, (1600, 700))
    print("SUN", ms.world_hdri(sun_azimuth=60, strength=0.8), flush=True)
    bpy.ops.mesh.primitive_plane_add(size=6)
    ms.apply_surface(bpy.context.object, "Dry Mud Ground")
    for i, v in enumerate("ABCDE"):
        ms.add_model("Dry Grass", ((i - 2) * 0.55, 0), rot_z=20 * i, variant=v, sink=0.0)
    ms.camera((0, -1.9, 0.45), (0, 0, 0.22), lens=45)
    bpy.context.scene.render.filepath = os.path.join(out, "plants.png")
    bpy.ops.render.render(write_still=True)


def surfaces(out):
    ms.setup_cycles(64, (800, 560))
    w = bpy.data.worlds.new("Fill")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)
    bg.inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 4.5, math.radians(1.5)
    sun.rotation_euler = (math.radians(62), 0, math.radians(-70))      # 28 deg high, from the left
    bpy.context.scene.collection.objects.link(sun)
    names = [n for n, k in ms.assets().items() if k == "surface"]
    tiles = []
    for i, name in enumerate(names):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=512, y_subdivisions=512, size=2, location=(i * 3, 0, 0))
        ob = bpy.context.object
        ms.apply_surface(ob, name, displace=True)
        tiles.append((name, ob))
    for i, (name, ob) in enumerate(tiles):
        for _, other in tiles:
            other.hide_render = other is not ob
        ms.camera((i * 3, -1.35, 1.25), (i * 3, 0.0, 0.0), lens=50)
        bpy.context.scene.render.filepath = os.path.join(out, f"surf_{i:02d}.png")
        bpy.ops.render.render(write_still=True)
        print("DONE", i, name, flush=True)


def sheet(out):
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import json, glob
    import acv_library as lib
    root = lib.path("03 Textures/Megascans surfaces (Fab, Standard License)")
    names = sorted(os.path.basename(os.path.dirname(d)) for d in glob.glob(os.path.join(root, "*", "")))
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    cols, tw, th, strip = 5, 800, 560, 46
    rows = math.ceil(len(names) / cols)
    sh = Image.new("RGB", (cols * tw, rows * (th + strip)), (18, 18, 18))
    dr = ImageDraw.Draw(sh)
    for i, name in enumerate(names):
        p = os.path.join(out, f"surf_{i:02d}.png")
        if not os.path.exists(p):
            continue
        meta = {}
        for j in glob.glob(os.path.join(root, name, "*.json")):
            meta = {m.get("key"): m.get("value") for m in json.load(open(j)).get("meta", []) if isinstance(m, dict)}
        x, y = (i % cols) * tw, (i // cols) * (th + strip)
        sh.paste(Image.open(p).convert("RGB"), (x, y))
        dr.text((x + 14, y + th + 9), f"{name}   tile {meta.get('scanArea', '?')}, depth {meta.get('height', '?')}",
                fill=(235, 235, 235), font=font)
    sh = sh.resize((sh.width * 3 // 5, sh.height * 3 // 5), Image.LANCZOS)
    sh.save(os.path.join(out, "surfaces_sheet.jpg"), quality=88)
    print("sheet", sh.size)


if __name__ == "__main__":
    if bpy is None:
        sheet(sys.argv[2])
    else:
        kit = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("--python") + 1]))
        sys.path.insert(0, kit)
        import acv_megascans as ms
        mode, out = sys.argv[sys.argv.index("--") + 1:][:2]
        os.makedirs(out, exist_ok=True)
        ms.clear_scene()
        {"forest": forest, "plants": plants, "surfaces": surfaces}[mode](out)
