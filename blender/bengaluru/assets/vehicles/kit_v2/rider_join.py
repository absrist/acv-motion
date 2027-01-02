"""rider_join.py: seat a rider (a rider-only ChatGPT sheet) on a bare two-wheeler (a bike-only sheet) as ONE object (PC, 2 Jan 2027).

A rider carved together with the bike left slabs between arms and chest; two hulls, each carved from its own 3 views,
are clean. The riders were asked for in a fixed pose (the prompts in GPT References): on a small scooter the seat is
0.78 m up, the floorboard 0.30 m, the grips 1.02 m; on a commuter motorcycle the seat 0.80 m, the pegs 0.35 m, the
grips 1.05 m. Placement (physics first: nobody floats, nobody sinks):
  - the bottom of the rider's seat (the lowest point of the side outline in the rear part, behind the knees) sits on
    the bike's seat top, 2 cm into the cushion, at the seat's middle (a pillion pair: the pillion's seat on the rear);
  - then the feet: if they end up under the floorboard or pegs, the rider is raised until they stand on them.
  - RJ_FIX = "name:dx,dz;..." moves one variant by hand after a look at the check renders.
Used by kit_make.py; veh_build.build does the hulls, UVs and materials.
"""
import bpy, os, json
import numpy as np
from mathutils import Vector

POSE = {"scooter": dict(seat=0.78, floor=0.30, grip=1.02), "moto": dict(seat=0.80, floor=0.35, grip=1.05)}


def _poly_profile(poly, x0, x1, top=True, step=0.01):
    """the top (or bottom) edge of a closed outline [[x, z], ...] sampled from x0 to x1: z or nan where the outline is absent"""
    P = np.asarray(poly, float); xs = np.arange(x0, x1 + 1e-9, step); out = np.full(len(xs), np.nan)
    A, B = P, np.roll(P, -1, 0)
    for i, x in enumerate(xs):
        m = ((A[:, 0] - x) * (B[:, 0] - x) <= 0) & (np.abs(B[:, 0] - A[:, 0]) > 1e-9)
        if not m.any(): continue
        t = (x - A[m, 0]) / (B[m, 0] - A[m, 0]); z = A[m, 1] + t * (B[m, 1] - A[m, 1])
        out[i] = z.max() if top else z.min()
    return xs, out


def seat_of_bike(J, pose):
    """x range and height of the bike's seat from its side outline: the long flat top between the handlebar column and the tail"""
    L = J["length_m"]; xs, zt = _poly_profile(J["side_poly"], -L / 2, L / 2, top=True)
    p = POSE[pose]; ok = np.abs(zt - p["seat"]) < 0.13                        # near the seat height the prompt asked for
    ok &= xs < 0.35 * L / 2                                                    # behind the handlebar column
    if not ok.any(): return -0.2 * L / 2, p["seat"], (-0.45, 0.05)
    # the longest run of seat-height samples
    runs, cur = [], []
    for i in range(len(xs)):
        if ok[i]: cur.append(i)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    r = max(runs, key=len); xa, xb = xs[r[0]], xs[r[-1]]
    return float((xa + xb) / 2), float(np.nanmedian(zt[r])), (float(xa), float(xb))


def seat_of_rider(R, pair=False):
    """the rider's seat point in the rider's own coords: the lowest bottom-edge point behind the knees (x, z)"""
    L = R["length_m"]; xs, zb = _poly_profile(R["side_poly"], -L / 2, L / 2, top=False)
    good = ~np.isnan(zb)
    if not good.any(): return 0.0, 0.45
    xg, zg = xs[good], zb[good]
    # the legs and feet are in front (+x) and low; the seat is in the rear part of the outline: the lowest bottom point there
    rear = xg < (xg.min() + (0.45 if not pair else 0.35) * (xg.max() - xg.min()))
    i = np.argmin(np.where(rear, zg, 9.0))
    return float(xg[i]), float(zg[i])


def feet_of_rider(R):
    """the lowest point of the rider (the soles): x and z (z is 0 in a traced outline: it starts at the ground line)"""
    P = np.asarray(R["side_poly"], float); i = np.argmin(P[:, 1]); return float(P[i, 0]), float(P[i, 1])


def _intervals(P, x):
    """the z ranges inside a closed outline along the vertical line at x, bottom first"""
    A, B = P, np.roll(P, -1, 0); m = ((A[:, 0] - x) * (B[:, 0] - x) < 0)
    if not m.any(): return []
    t = (x - A[m, 0]) / (B[m, 0] - A[m, 0]); z = np.sort(A[m, 1] + t * (B[m, 1] - A[m, 1]))
    return [(z[i], z[i + 1]) for i in range(0, len(z) - 1, 2)]


def cut_arm_slab(rider, R, y_in=0.15):
    """Three views carve a solid plank between the arms and the chest (the side view sees the arms, the front view the chest
    between them). Cut it away: in front of the chest, between the arms (|y| < y_in), from just over the thighs to just over
    the forearms, all measured on the side outline. Returns the box or None."""
    P = np.asarray(R["side_poly"], float); Ht = P[:, 1].max()
    hz = (P[:, 1] > Ht - 0.24) & (P[:, 1] < Ht - 0.06)
    if not hz.any(): return None
    chest = P[hz, 0].max() - 0.06                                          # the visor front, a little back: the chest
    armz = (P[:, 1] > 0.45) & (P[:, 1] < Ht - 0.30); fist = P[armz, 0].max() if armz.any() else chest
    legs, arms = [], []
    for x in np.arange(chest + 0.03, fist - 0.02, 0.01):
        iv = _intervals(P, x)
        ar_ = [I for I in iv[1:] if I[1] < Ht - 0.25]                      # the arm: over the thighs, under the helmet
        if len(iv) >= 2 and ar_: legs.append(iv[0][1]); arms.append(ar_[0][1])
    if len(legs) < 3: return None
    z0, z1 = max(legs) + 0.015, min(max(arms) + 0.03, Ht - 0.30)        # never into the helmet
    if z1 - z0 < 0.04: return None
    import bmesh as _bm
    bx = bpy.data.meshes.new("rj_cut"); b_ = _bm.new()
    _bm.ops.create_cube(b_, size=1.0); b_.to_mesh(bx); b_.free()
    co = bpy.data.objects.new("rj_cut", bx); bpy.context.scene.collection.objects.link(co)
    co.location = ((chest + fist + 0.4) / 2, 0.0, (z0 + z1) / 2); co.scale = (fist + 0.4 - chest, 2 * y_in, z1 - z0)
    md = rider.modifiers.new("rj_cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = co
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(rider.evaluated_get(dg))
    old = rider.data; rider.modifiers.remove(md); rider.data = me; me.name = old.name
    if old.users == 0: bpy.data.meshes.remove(old)
    bpy.data.objects.remove(co); bpy.data.meshes.remove(bx)
    return (round(chest, 2), round(fist, 2), round(z0, 2), round(z1, 2))


def make(bike_js, rider_js, name, coll, pose="scooter", build=None, fix=None):
    """build the bare bike and the rider, seat the rider, join them into one object named `name` (origin = the bike's)"""
    Jb = json.load(open(bike_js)); Jr = json.load(open(rider_js)); p = POSE[pose]
    pair = "pillion" in os.path.basename(rider_js)
    sx, sz, (sa, sb) = seat_of_bike(Jb, pose)
    rx, rz = seat_of_rider(Jr, pair)
    target_x = (sa + 0.62 * (sb - sa)) if not pair else (sa + 0.22 * (sb - sa))   # solo: middle-front of the seat; a pair: the pillion on the rear
    dx = target_x - rx; dz = (sz - 0.02) - rz
    fx, fz = feet_of_rider(Jr)
    if fz + dz < p["floor"] - 0.03: dz = p["floor"] - fz                          # the soles stand on the floorboard or the pegs, never under them
    if fix: dx += fix[0]; dz += fix[1]
    bike = build(bike_js, name + "__bike", coll, kind="two_wheeler")
    rider = build(rider_js, name + "__rider", coll, kind="rider")
    cut = None if pair else cut_arm_slab(rider, Jr)
    rider.data.transform(__import__("mathutils").Matrix.Translation(Vector((dx, 0.0, dz))))
    with bpy.context.temp_override(active_object=bike, selected_editable_objects=[bike, rider], selected_objects=[bike, rider]):
        bpy.ops.object.join()
    bike.name = name; bike.data.name = name
    bike["acv_rider"] = os.path.basename(rider_js); bike["acv_seat"] = (round(dx, 3), round(dz, 3))
    print("RIDER %s: seat %.2f..%.2f m at %.2f m, rider seat (%.2f, %.2f) -> moved (%.2f, %.2f)%s" % (
        name, sa, sb, sz, rx, rz, dx, dz, " pair" if pair else ""), "| arm slab cut (chest, fist, z0, z1):", cut, flush=True)
    return bike
