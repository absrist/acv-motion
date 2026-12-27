"""A country bus of about 2002, seen from outside and from inside (PC, 27 Dec 2026, for Chapter IX: "He stops a bus."). Low-poly with real textures, no word, no number, no emblem, never red.
Checked against real pictures of the ordinary village buses of Karnataka and Tamil Nadu (Wikimedia Commons: Gokak bus depot, Puttaparthi): 1 wide windscreen, 4 round lamps, a slatted grille, the front door right behind the front corner, no glass in the side windows but 3 steel bars, 2 seats on the left, 3 on the right, the driver on the right.
    import bus9 as BU
    b = BU.build("ACV_bus", people=14)        nose = +x, wheels on z 0, left (the doors) = +y; b.root is the empty to move
    b.drive(frame, metres)                     turns the wheels (key it with the place)
    b.standing(x, y)                           the place on the floor for somebody who stands, in the bus's own metres
Sizes: 10.45 x 2.44 x 3.16 m, floor at 0.98, seats 0.445 over it, axles at +2.90 and -2.50."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VEER = os.path.dirname(HERE); sys.path[:0] = [os.path.join(VEER, k) for k in ("chapter6", "chapter3", "chapter2", "flashback", "figures", "ambulance")]
from kit6 import *
import people3d as PP, seat3d as ST
PP.LOOKS.setdefault("cab_dark", ((.16, .17, .15), .975, .42, .0, .85))
W2, Z0, SILL, TOP, EAVE, CROWN, FLOOR = 1.22, .46, 1.70, 2.54, 2.78, 3.16, .98
XF, XR, WR, ARCH = 2.90, -2.50, .50, .66
FRONT = [(5.00, 1.22), (5.10, 1.195), (5.17, 1.12), (5.205, 1.00), (5.235, .60), (5.25, 0), (5.235, -.60), (5.205, -1.00), (5.17, -1.12), (5.10, -1.195), (5.00, -1.22)]      # the front seen from above
REAR = [(-5.02, -1.22), (-5.12, -1.19), (-5.18, -1.10), (-5.20, -.90), (-5.20, 0), (-5.20, .90), (-5.18, 1.10), (-5.12, 1.19), (-5.02, 1.22)]
DOORS = ((4.18, 4.92), (-4.55, -3.80)); BAYS = [3.62 - 1.06 * i for i in range(8)]      # window posts from the front door to the rear one
lean = lambda z: -.17 * max(0, (z - 1.50) / 1.2) ** 1.1      # the windscreen leans back a little


class Bus: pass


def mix_paint(name, dark, light, rough=(.34, .62), scale=.7, coat=.25):
    m = photo_grey(name, "painted_concrete", dark, light, rough, scale, coat=coat, coat_r=.22, nstr=.18); return m


def build(name="ACV_bus", people=14, seed=4, load=True, board=True, lamp=1.0, inside=1.0, log=print, look="cab_dark", kinds=("man-lungi-sitting", "leader-tall-sitting"), empty=()):
    n = lambda s: f"{name}_{s}"; b = Bus(); root = bpy.data.objects.new(name, None); C.col().objects.link(root); b.root = root; b.name = name; rs = random.Random(seed); parts = []; put = lambda o: (parts.append(o), o)[1]
    cream = mix_paint(n("cream"), "#a3a59c", "#c0c1b8", scale=1.25); green = mix_paint(n("green"), "#2b3634", "#3a4744", scale=1.25); dk = grain(solid(n("dark"), "#141716", .62), 300, .2, .0006); rub = grain(solid(n("rubber"), "#101211", .80), 500, .25, .0006); steel = solid(n("steel"), "#8d928f", .30, .85); alu = solid(n("strip"), "#a6aaa4", .42, .35); vin = grain(solid(n("seat"), "#303735", .50), 420, .30, .0008); lin_ = mix_paint(n("lining"), "#7d8178", "#94978d", (.5, .8), 1.6, 0); fl = photo_grey(n("floor"), "concrete_floor_worn_001", "#23262a", "#3d4140", (.55, .85), 1.2, nstr=.3); rim = solid(n("rim"), "#767b77", .5, .4)
    def slab(nm, out, y0, y1, mat, bevel=0.0):      # an outline (x, z), given a thickness along y
        k = len(out); V = [(x, y0, z) for x, z in out] + [(x, y1, z) for x, z in out]; F = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]; return put(K.mesh(n(nm), V, F, mat, smooth=False, bevel=bevel))
    def arch(xc): return [(xc + ARCH * math.cos(a), max(Z0, WR + ARCH * math.sin(a))) for a in np.linspace(math.pi, 0, 15)]
    def side(x0, x1): out = [(x0, Z0)]; [out.extend(arch(xc)) for xc in (XR, XF) if x0 < xc < x1]; return out + [(x1, Z0), (x1, SILL), (x0, SILL)]
    # ---------------------------------------------------------------- the 2 sides: dark green-grey below, pale above, bare metal strips, seams
    WAIST = 1.18
    for s, runs in ((1, ((-5.02, -4.55), (-3.80, 4.18), (4.92, 5.0))), (-1, ((-5.02, 5.0),))):
        for i, (x0, x1) in enumerate(runs):
            o = slab(f"side{s}{i}", side(x0, x1), s * (W2 - .045), s * W2, green); o.data.materials.append(cream)
            slab(f"belt{s}{i}", [(x0, WAIST), (x1, WAIST), (x1, SILL), (x0, SILL)], s * (W2 - .02), s * (W2 + .006), cream)
            put(Y.boxes(n(f"strip{s}{i}"), [(((x0 + x1) / 2, s * (W2 + .010), z), (x1 - x0, .016, h)) for z, h in ((WAIST, .045), (SILL - .02, .040))], alu, .004)); put(Y.boxes(n(f"seam{s}{i}"), [((x, s * (W2 + .0072), (WAIST + SILL) / 2), (.007, .003, SILL - WAIST - .07)) for x in np.arange(x0 + .53, x1 - .3, 1.06)] + [((x, s * (W2 + .0012), .82), (.007, .003, .62)) for x in np.arange(x0 + .35, x1 - .2, 1.06) if min(abs(x - XF), abs(x - XR)) > ARCH + .03], dk))
        for xc in (XF, XR):      # a raised lip round every wheel, and the dark well behind it
            put(K.tube(n(f"lip{s}{xc}"), [(x, s * (W2 + .004), z) for x, z in arch(xc)], .017, green, 2)); put(C.box(n(f"well{s}{xc}"), (xc, s * .86, .74), (1.42, .60, .60), dk, 0))
        put(Y.boxes(n(f"eave{s}"), [((-.01, s * (W2 - .02), (TOP + EAVE) / 2), (10.02, .05, EAVE - TOP))], cream, .008)); put(Y.boxes(n(f"vent{s}"), [((x + k * .085, s * (W2 + .0062), TOP + .15 + j * .045), (.060, .004, .014)) for x in np.arange(-4.3, 3.6, 1.06) for k in range(-3, 4) for j in range(2)], dk)); put(K.tube(n(f"gutter{s}"), [(-5.0, s * (W2 + .012), EAVE), (4.98, s * (W2 + .012), EAVE)], .014, alu, 2))
        # window posts, frames, 3 steel bars: no glass
        xs = [BAYS[i] for i in range(8)] + ([4.18, 4.92, -4.55] if s == 1 else [4.62, -4.86]); fr = [((x, s * (W2 - .025), (SILL + TOP) / 2), (.075, .05, TOP - SILL)) for x in xs]; put(Y.boxes(n(f"post{s}"), fr, cream, .008)); run = (-3.80, 4.18) if s == 1 else (-4.86, 4.62); put(Y.boxes(n(f"frame{s}"), [((sum(run) / 2, s * (W2 - .020), z), (run[1] - run[0], .058, .038)) for z in (SILL + .015, TOP - .015)], alu, .005))
        rng = [(a, c) for a, c in zip(BAYS, BAYS[1:])] + ([(-3.80, -4.86)] if s == -1 else []); put(Q.tubes(n(f"bars{s}"), [([(a - .03, s * (W2 - .012), z), (c + .03, s * (W2 - .012), z)], .0095, .0095, 8) for a, c in rng for z in (1.86, 2.01, 2.16)], steel))
        put(Y.boxes(n(f"rearpost{s}"), [((-4.95, s * (W2 - .03), (SILL + TOP) / 2), (.15, .055, TOP - SILL))], cream, .01)); put(slab(f"lining{s}", [(-5.0, FLOOR), (4.18, FLOOR), (4.18, SILL), (-5.0, SILL)] if s == -1 else [(-3.80, FLOOR), (4.18, FLOOR), (4.18, SILL), (-3.80, SILL)], s * (W2 - .075), s * (W2 - .05), lin_))
    # ---------------------------------------------------------------- front and rear: bent sheets, seen from above as in FRONT and REAR
    def sheet(nm, plan, zs, mat, off=0.0, ln=lean, smooth=True): V = [(x + ln(z) + off, y, z) for z in zs for x, y in plan]; k = len(plan); F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(zs) - 1) for i in range(k - 1)]; o = K.mesh(n(nm), V, F, mat, smooth=smooth); m_ = o.modifiers.new("t", "SOLIDIFY"); m_.thickness = .03; m_.offset = 1; return put(o)
    zero = lambda z: 0.0; sheet("nose_low", FRONT, (Z0 - .04, .80), green); sheet("nose", FRONT, (.80, 1.20, 1.50), cream); sheet("brow", FRONT, (2.50, 2.64, EAVE), cream)
    for s in (0, 1): p = FRONT[:3] if s == 0 else FRONT[-3:]; sheet(f"pillar{s}", p, (1.50, 2.00, 2.50), cream)
    sheet("tail_low", REAR, (Z0, WAIST), green, 0, zero); sheet("tail", REAR, (WAIST, SILL), cream, 0, zero); sheet("tail_top", REAR, (TOP, EAVE), cream, 0, zero); [sheet(f"tail_post{i}", p, (SILL, TOP), cream, 0, zero) for i, p in enumerate((REAR[:4], [(-5.20, -.05), (-5.20, .05)], REAR[-4:]))]
    gl = clear(n("glass"), (.90, .95, .94), .62, .05, .55); g = FRONT[2:-2]; g = [g[0]] + [tuple(np.array(a) * (1 - t) + np.array(c) * t) for a, c in zip(g, g[1:]) for t in (.5, 1)]; V = [(x + lean(z) - .012, y * .995, z) for z in (1.50, 1.83, 2.17, 2.50) for x, y in g]; k = len(g); ws = put(K.mesh(n("glass_front"), V, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(3) for i in range(k - 1)], gl)); ws.visible_shadow = False; b.glass = ws
    ring = [(x + lean(1.50) + .012, y, 1.505) for x, y in g] + [(x + lean(2.50) + .012, y, 2.495) for x, y in g[::-1]]; put(K.tube(n("glass_rubber"), ring, .020, rub, 2, cyclic=True)); put(Q.tubes(n("wipers"), [([(5.25 + lean(2.46) + .03, y, 2.46), (5.25 + lean(1.98) + .034, y - .06, 1.98), (5.25 + lean(1.62) + .034, y - .10, 1.62)], .009, .007, 6) for y in (1.00, -.34)], dk)); rw = put(K.mesh(n("glass_rear"), [(-5.19, y, z) for z in (SILL, TOP) for y in (-.9, .9)], [(0, 1, 3, 2)], gl)); rw.visible_shadow = False
    # the face: a slatted grille, 2 square housings with 2 round lamps each, a bumper, a blank plate, mirrors on arms
    fx = 5.262; put(Y.boxes(n("grille_bed"), [((fx - .006, 0, 1.02), (.02, .92, .46))], dk, .004)); put(Y.boxes(n("grille"), [((fx + .012, 0, .82 + .058 * i), (.022, .88, .026)) for i in range(8)] + [((fx + .010, s * .455, 1.02), (.030, .030, .48)) for s in (-1, 1)] + [((fx + .010, 0, z), (.030, .94, .030)) for z in (.785, 1.255)], alu, .004)); hx = 5.232
    for s in (-1, 1):
        put(C.box(n(f"lampbox{s}"), (hx, s * .82, 1.02), (.06, .47, .27), dk, .022)); put(Q.tubes(n(f"mirror_arm{s}"), [([(4.98, s * 1.20, 2.30), (5.20, s * 1.42, 2.26), (5.22, s * 1.45, 1.98)], .011, .011, 7), ([(5.04, s * 1.20, 1.72), (5.22, s * 1.45, 1.80)], .009, .009, 7)], dk)); put(C.box(n(f"mirror{s}"), (5.235, s * 1.46, 2.02), (.045, .19, .32), dk, .02, rot_z=-s * .12))
    lens = emit(n("headlamp"), "#ffe7c4", 40.0); b.lens = next(q for q in lens.node_tree.nodes if q.type == "EMISSION"); chrome = solid(n("chrome"), "#b9bdb8", .18, .9)
    for i, y in enumerate((.71, .93, -.71, -.93)):
        o = K.lathe(n(f"headlamp{i}"), [(0, .030), (.045, .027), (.074, .014), (.080, 0)], lens, 32); r_ = K.lathe(n(f"headring{i}"), [(.080, -.004), (.084, .020), (.093, .022), (.098, .004), (.098, -.01)], chrome, 32)
        for q in (o, r_): q.data.transform(Matrix.Rotation(math.radians(90), 4, "Y")); q.location = (hx + .032, y, 1.02); q.visible_shadow = False; put(q)
    put(C.box(n("bumper"), (5.300, 0, .60), (.09, 2.36, .19), dk, .03)); put(C.box(n("plate"), (5.350, 0, .60), (.012, .50, .11), solid(n("plate"), "#8f918a", .6), .004)); board and put(C.box(n("board"), (5.02, .76, 1.60), (.012, .52, .13), solid(n("board"), "#b9bab0", .8), .006))
    put(C.box(n("bumper_rear"), (-5.26, 0, .58), (.08, 2.30, .17), dk, .03)); tail = emit(n("taillamp"), "#a00c06", 1.5); b.tail = next(q for q in tail.node_tree.nodes if q.type == "EMISSION"); [put(C.box(n(f"taillamp{s}"), (-5.215, s * 1.00, .93), (.03, .15, .10), tail, .012)) for s in (-1, 1)]; put(Q.tubes(n("ladder"), [([(-5.30, y, .66), (-5.30, y, 2.98), (-5.12, y, 3.22)], .015, .015, 8) for y in (-.62, -.24)] + [([(-5.30, -.62, z), (-5.30, -.24, z)], .012, .012, 7) for z in np.arange(.80, 2.95, .30)], dk))
    # ---------------------------------------------------------------- the roof: a loaf; its underside is the ceiling
    edge_ = [(x + (lean(EAVE) if x > 0 else 0), y) for x, y in FRONT] + REAR; mid = [(x, -W2) for x in np.linspace(4.2, -4.4, 9)]; edge_ = [(x + (lean(EAVE)), y) for x, y in FRONT] + mid + REAR + [(x, W2) for x in np.linspace(-4.4, 4.2, 9)]; ds = (0, .03, .08, .16, .28, .45, .68, .95, 1.18); k = len(edge_)
    def loaf(nm, mat, dz, share, thick=0): V = [(x * (1 - d / 5.2) * share, y * (1 - d / W2) * share, EAVE + dz + (CROWN - EAVE) * (1 - (1 - d / W2) ** 3.1)) for d in ds for x, y in edge_]; F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(ds) - 1) for i in range(k)] + [tuple((len(ds) - 1) * k + i for i in range(k))]; return put(K.mesh(n(nm), V, F, mat))
    loaf("roof", cream, 0, 1.0); loaf("ceiling", lin_, -.045, .985)
    if load:      # a carrier with sacks and cloth bundles, as on every village bus
        rl = [([(x, s * .92, 3.04), (x, s * .92, 3.28)], .010, .010, 7) for x in np.arange(-4.4, .9, .88) for s in (-1, 1)] + [([(-4.4, s * .92, z), (.88, s * .92, z)], .012, .012, 7) for s in (-1, 1) for z in (3.18, 3.28)] + [([(x, -.92, z), (x, .92, z)], .012, .012, 7) for x in (-4.4, .88) for z in (3.18, 3.28)]; put(Q.tubes(n("carrier"), rl, dk)); cv = grain(solid(n("canvas"), "#2b302e", .88), 420, .30, .0008); jt = grain(solid(n("bundle"), "#4a4941", .92), 300, .35, .001); X, Y_ = np.meshgrid(np.linspace(-4.25, -.55, 96), np.linspace(-.84, .84, 46), indexing="ij"); e_ = SS((1 - np.abs((X + 2.4) / 1.85) ** 5) * 1.6) * SS((1 - np.abs(Y_ / .84) ** 4) * 1.5); hh = e_ * (.30 + .10 * Q.fbm(X * 1.0, Y_ * 1.0, .85, 2, 5) + .035 * Q.fbm(X, Y_, .28, 2, 8)) + .012 * Q.fbm(X, Y_, .12, 2, 11); zt = np.maximum(3.05 + .06 * (1 - (Y_ / .84) ** 2), 0) + np.maximum(hh, 0); nx, ny = X.shape; put(K.mesh(n("load"), [(float(a), float(c), float(d)) for a, c, d in zip(X.ravel(), Y_.ravel(), zt.ravel())], [(i * ny + j, i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j) for i in range(nx - 1) for j in range(ny - 1)], cv)); put(Q.tubes(n("ropes"), [([(float(X[i, j]), float(Y_[i, j]), float(zt[i, j]) + .008) for j in range(0, ny, 3)], .009, .009, 6) for i in (14, 34, 55, 77)], jt))
        for i, (x, y, r, h, sx, rz) in enumerate(((-.12, .34, .26, .24, 1.15, .3), (.42, -.28, .24, .22, 1.25, 1.2))):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); ph = [rs.uniform(0, 6) for _ in range(4)]
            for v in bm.verts: c = v.co; q = 1 + .06 * math.sin(3 * c.x + ph[0]) * math.cos(4 * c.y + ph[1]) + .035 * math.sin(9 * c.x + 5 * c.z + ph[2]) + .03 * math.sin(11 * c.y - 4 * c.x + ph[3]); m_ = max(abs(c.x), abs(c.y), abs(c.z)) ** .35; v.co = Vector((c.x * q * r * sx / m_, c.y * q * r / m_, max(-.75, c.z) * q * h / m_))
            o = FB.new_obj(n(f"load{i}"), bm, [jt], smooth=True); o.location = (x, y, 3.11 + h * .72); o.rotation_euler.z = rz; put(o)
    # ---------------------------------------------------------------- the wheels: 1 pair in front, twins behind; 8 holes show that they turn
    b.wheels = []
    for i, (x, y, tw) in enumerate(((XF, 1.06, 0), (XF, -1.06, 0), (XR, 1.04, 1), (XR, -1.04, 1))):
        s = 1 if y > 0 else -1; t_ = K.lathe(n(f"tyre{i}"), [(.29, .10), (.33, .125), (.44, .130), (.485, .105), (.50, .070), (.50, -.070), (.485, -.105), (.44, -.130), (.33, -.125), (.29, -.10)], rub, 48); r_ = K.lathe(n(f"rim{i}"), [(0, .045 if not tw else -.02), (.085, .045 if not tw else -.02), (.095, .010 if not tw else -.05), (.17, -.005 if not tw else -.075), (.24, .012 if not tw else -.055), (.262, .085), (.300, .098)], rim, 40); hs = [K.lathe(n(f"hole{i}{j}"), [(0, .004), (.027, .004), (.029, -.004)], dk, 14) for j in range(8)]
        for j, h in enumerate(hs): a = j * math.pi / 4; h.data.transform(Matrix.Translation((math.cos(a) * .205, math.sin(a) * .205, (.006 if not tw else -.058))))
        ob = [t_, r_] + hs
        if tw: q = t_.copy(); C.col().objects.link(q); q.name = n(f"twin{i}"); ob.append(q)
        e = bpy.data.objects.new(n(f"wheel{i}"), None); C.col().objects.link(e); e.parent = root; e.location = (x, y, WR); b.wheels.append(e)
        for o in ob: o.parent = e; o.rotation_euler = (math.radians(-90 * s), 0, 0); o.location = (0, -s * .27 if o.name == n(f"twin{i}") else 0, 0)
    put(Y.boxes(n("chassis"), [((0, 0, .72), (9.9, 1.5, .42))], dk)); put(C.box(n("tank"), (.3, -.95, .60), (1.1, .40, .40), dk, .08))
    # ---------------------------------------------------------------- inside: floor, steps, benches with steel rails, engine cover, wheel, 3 dim lamps
    put(Y.boxes(n("floor_main"), [((-.05, -.20, FLOOR - .025), (9.9, 1.96, .05)), ((.19, .98, FLOOR - .025), (7.98, .40, .05)), ((-4.78, .98, FLOOR - .025), (.46, .40, .05))], fl))
    for x0, x1 in DOORS: put(Y.boxes(n(f"steps{x0}"), [(((x0 + x1) / 2, .98, z), (x1 - x0, .46 - d, .04)) for z, d in ((.50, 0), (.74, .14))] + [(((x0 + x1) / 2, .80 + (0 if z < .6 else .14), z + .12), (x1 - x0, .02, .24)) for z in (.50, .74)], fl)); put(Q.tubes(n(f"doorpole{x0}"), [([(x, 1.10, .60), (x, 1.10, 2.56)], .013, .013, 8) for x in (x0 + .07, x1 - .07)], steel))
    seats = []; cu, bk, rails = [], [], []
    for i in range(8):
        x = 2.42 - .82 * i
        for y0, y1 in ((.33, 1.13), (-1.13, -.04)):
            if i == 7 and y0 > 0: continue      # the rear door
            w = y1 - y0; yc = (y0 + y1) / 2; cu.append(((x, yc, FLOOR + .400), (.42, w, .09))); bk += [((x - .225 - .055 * j, yc, FLOOR + .56 + .115 * j), (.045, w, .118)) for j in range(4)]; rails += [([(x - .425, y0 + .015, FLOOR + .47), (x - .450, y0 + .015, FLOOR + 1.00), (x - .455, y0 + .06, FLOOR + 1.035), (x - .455, y1 - .06, FLOOR + 1.035), (x - .450, y1 - .015, FLOOR + 1.00), (x - .425, y1 - .015, FLOOR + .47)], .0135, .0135, 8)] + [([(x + d, y, FLOOR), (x + d, y, FLOOR + .36)], .013, .013, 7) for d in (-.16, .16) for y in (y0 + .05, y1 - .05)]
            nn = 2 if y0 > 0 else 3; seats += [(x - .03, y) for y in ((.50, .84) if y0 > 0 else (-.86, -.54, -.22))]
    cu.append(((-4.72, -.10, FLOOR + .400), (.42, 2.05, .09))); bk.append(((-4.96, -.10, FLOOR + .72), (.06, 2.05, .56))); seats += [(-4.72, y) for y in (-.84, -.45, -.05, .38)]
    put(Y.boxes(n("cushions"), cu, vin, .03)); put(Y.boxes(n("backs"), bk, vin, .012)); put(Q.tubes(n("rails"), rails, steel)); hr = [([(-4.5, y, 2.88), (3.55, y, 2.88)], .013, .013, 8) for y in (-.40, .60)] + [([(x - .455, y, FLOOR + 1.03), (x - .455, y, 2.88)], .013, .013, 8) for x in (.78 - .82, -2.50) for y in (-.06, .35)] + [([(3.55, y, 2.88), (3.55, y, 3.05)], .010, .010, 6) for y in (-.40, .60)]; put(Q.tubes(n("handrails"), hr, steel))
    put(C.box(n("engine"), (4.36, .16, FLOOR + .24), (1.18, .78, .50), vin, .10)); put(C.box(n("dash"), (4.90, 0, 1.34), (.26, 2.18, .30), dk, .04)); put(C.box(n("driver_base"), (3.86, -.72, FLOOR + .17), (.42, .44, .34), dk, .03)); put(C.box(n("driver_seat"), (3.86, -.72, FLOOR + .400), (.46, .48, .09), vin, .035)); put(Y.boxes(n("driver_back"), [((3.625 - .02 * j, -.72, FLOOR + .52 + .115 * j), (.05, .46, .118)) for j in range(4)], vin, .015))
    wh = put(K.tube(n("steering"), [(.245 * math.cos(a), .245 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 37)[:-1]], .014, dk, 3, cyclic=True)); sp = put(Q.tubes(n("spokes"), [([(0, 0, -.03), (.235 * math.cos(a), .235 * math.sin(a), 0)], .010, .008, 6) for a in (.5, 2.6, 4.7)] + [([(0, 0, -.02), (.0, 0, -.62)], .020, .022, 8)], dk))
    for o in (wh, sp): o.location = (4.50, -.72, FLOOR + .80); o.rotation_euler = (0, math.radians(-28), 0)
    put(Q.tubes(n("gear"), [([(4.05, -.30, FLOOR + .05), (4.10, -.34, FLOOR + .62)], .012, .010, 7)], dk)); dm = emit(n("dome"), "#ffc98c", 7.0 * inside); b.dome = next(q for q in dm.node_tree.nodes if q.type == "EMISSION"); b.inside = []
    for i, x in enumerate((2.75, -.60, -3.75)):
        o = K.lathe(n(f"dome{i}"), [(0, -.045), (.05, -.040), (.085, -.018), (.095, 0)], dm, 28); o.location = (x, .14, 3.105); o.visible_shadow = False; put(o); l = K.lamp(n(f"inside{i}"), "POINT", (x, .14, 2.96), 17 * inside, (1.0, .74, .45), shadow_soft_size=.10); l.visible_camera = False; put(l); b.inside.append(l)
    b.beams = []; b.tails = []
    for s in (1, -1):
        l = K.lamp(n(f"beam{s}"), "SPOT", (5.36, s * .82, 1.02), 900 * lamp, (1.0, .86, .66), spot_size=math.radians(56), spot_blend=.60, shadow_soft_size=.07); l.rotation_euler = (0, math.radians(-90 + 3.2), math.radians(-s * 1.5)); l.visible_camera = False; put(l); b.beams.append(l)
        t = K.lamp(n(f"tailglow{s}"), "SPOT", (-5.24, s * 1.0, .93), 26 * lamp, (1.0, .030, .012), (-9.0, s * 1.1, 0), spot_size=math.radians(120), spot_blend=1.0, shadow_soft_size=.06); t.visible_camera = False; put(t); b.tails.append(t)
    # ---------------------------------------------------------------- the driver and the passengers: dark shapes that share 3 bodies
    b.people = []
    if people:
        col = bpy.data.collections.new(n("riders")); C.col().children.link(col); made = []
        for i, (kd, h, mr) in enumerate(((kinds[0], 1.68, False), (kinds[1], 1.70, True), (kinds[0], 1.62, True))): f = ST.man(n(f"rider{i}"), kd, h, look, seat=.445, coll=col, mirror=mr); ST.key(f, 1, lean=(6, 2, 10)[i], turn=(0, 9, -7)[i], nod=(4, 0, 12)[i]); made.append(f)
        def sit(f, x, y, turn=0.0): f.parent = root; f.location = (x, y, FLOOR); f.rotation_euler = (0, 0, math.radians(-90 + turn)); b.people.append(f)
        def twin(src, nm):      # the same body once more, without a new mesh
            e = bpy.data.objects.new(nm, None); col.objects.link(e); [e.__setitem__(k_, src[k_]) for k_ in src.keys()]
            for c in src.children: q = c.copy(); q.parent = e; q.matrix_parent_inverse = c.matrix_parent_inverse.copy(); col.objects.link(q)
            e.scale = src.scale * rs.uniform(.965, 1.03); return e
        free = [p for p in seats if not any(abs(p[0] - e[0]) < .3 and abs(p[1] - e[1]) < .25 for e in empty)]; rs.shuffle(free); near = sorted(free, key=lambda p: -p[0]); take = free[:people]; sit(made[0], 3.86, -.72); b.driver = made[0]
        for i, (x, y) in enumerate(take): f = made[1 + i] if i < 2 else twin(made[1 + i % 2] if i % 3 else made[0], n(f"rider{i + 3}")); sit(f, x + rs.uniform(-.02, .02), y, rs.uniform(-9, 9))
        bpy.context.view_layer.update(); out = []
        for f in b.people:
            for c in f.children: a_ = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get("co", a_); mw = np.array(root.matrix_world.inverted() @ c.matrix_world); y_ = a_.reshape(-1, 3) @ mw[1, :3] + mw[1, 3]; out += [(f.name, round(float(y_.min()), 2), round(float(y_.max()), 2))] if np.abs(y_).max() > W2 - .06 else []
        log("riders", len(take), "+ driver; through the wall:", out or "nobody")
    for o in parts:
        if o.parent is None: o.parent = root
    b.seats = seats; b.standing = lambda x, y: Vector((x, y, FLOOR))
    def drive(frame, metres):
        for w_ in b.wheels: w_.rotation_euler.y = metres / WR; w_.keyframe_insert("rotation_euler", index=1, frame=frame)
    b.drive = drive; b.parts = parts; log("bus", len(parts), "parts,", sum(len(o.data.polygons) for o in parts if o.type == "MESH"), "faces"); return b


if __name__ == "__main__":      # a look at the bus alone: blender -b --factory-startup -y --python bus9.py -- <out.blend> <still.png> <samples> <frames 1,2,3,4>
    OUTB, STILL, SMP, FR = K.args(); log = lambda *a: print("[bus]", *a, flush=True); C.reset(); M = P.materials(); C.plane("ACV_ground", -30, 30, -30, 30, 0, photo_grey("ACV_ground_tar", "asphalt_02", "#3a3e3c", "#5a5e5a", (.5, .8), .9), 1, 1); b = build(log=log)
    C.light("dusk", key_energy=1.4, key_rot=(48, 0, 128), world_strength=1.1); sc = bpy.context.scene; V_ = [((10.6, 5.4, 1.75), (2.6, .2, 1.45), 35), ((-9.6, 6.4, 2.1), (-1.6, 0, 1.5), 35), ((-.35, .15, 2.12), (4.9, .02, 1.92), 28), ((1.2, 7.2, 1.5), (1.4, 0, 1.75), 32)]; cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); C.col().objects.link(cam); sc.camera = cam; cd.clip_start = .02
    for i, (p, q, ln) in enumerate(V_, 1): cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cd.lens = ln; [cam.keyframe_insert(k, frame=i) for k in ("location", "rotation_euler")]; cd.keyframe_insert("lens", frame=i)
    sc.frame_start, sc.frame_end = 1, 4; bpy.context.scene.frame_set(1); Q.finish(OUTB, STILL, SMP, FR or "1,2,3,4", E("EXP", ".3"), log)
