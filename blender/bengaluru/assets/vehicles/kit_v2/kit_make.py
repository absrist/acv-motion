"""Build the close-up vehicle kit v2 into one .blend the city stages can load (PC, 2027-01-02).

  blender -b --factory-startup --python kit_make.py
Writes ACV_vehicle_kit_v2_<yyyymmdd_hhmm>.blend next to this file (a new file every time; images packed).
One collection per traffic kind, named ACV_k2_<kind> (the kinds of the junction traffic: auto, bus, hatchback, motorbike,
scooter, sedan, suv, truck), holding that kind's variants. Only variants with a person on them go into motorbike and
scooter: a two-wheeler that drives needs a rider (Principles 02).
"""
import bpy, os, sys, glob, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import veh_build as VB
import rider_join as RJ

# kind -> variants (json names) in order of preference; a kind with none of its own borrows the next best
KIT = {
    "hatchback": ["hatch"],
    "sedan": ["sedan"],
    "suv": ["suv"],
    "bus": ["bus_sarige", "bus_vajra"],
    "auto": ["auto"],
    "truck": ["truck"],
    "motorbike": ["moto_rider_moto_reflective", "moto_commuter"],          # moto_rider_<r> = moto_bare + rider_<r> (a motorcycle pose)
    "scooter": ["scooter_rider_commuter", "scooter_rider_poncho", "scooter_rider_delivery", "scooter_rider_pillion", "scooter_commuter"],
}
BORROW = {"suv": ["sedan", "hatchback"], "sedan": ["hatchback"], "hatchback": ["sedan"], "truck": [], "bus": [], "auto": [],
          "motorbike": [], "scooter": []}
# real tyre radii (m): 165/80 R14, 185/65 R15, 215/60 R17, 10.00 R20 (BMTC buses), 4.00-8 (autos), 8.25 R20 (lorries)
TYRE_R = {"hatch": 0.31, "sedan": 0.31, "suv": 0.345, "bus_sarige": 0.52, "bus_vajra": 0.52, "auto": 0.205, "truck": 0.485}
# RJ_FIX="scooter_rider_poncho:0.03,-0.01;..." moves a seated rider by hand (m, along the bike and up)
FIX = {k: tuple(float(x) for x in v.split(",")) for k, v in (e.split(":") for e in os.environ.get("RJ_FIX", "").split(";") if ":" in e)}
KIND_OF = {"hatchback": "car", "sedan": "car", "suv": "car", "bus": "bus", "auto": "auto", "truck": "truck",
           "motorbike": "two_wheeler", "scooter": "two_wheeler"}

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
scn = bpy.context.scene; root = bpy.data.collections.new("ACV_k2_kit"); scn.collection.children.link(root)
made = {}
for kind, variants in KIT.items():
    col = bpy.data.collections.new("ACV_k2_" + kind); root.children.link(col); made[kind] = []
    for v in variants:
        if "_rider_" in v:                                               # a bare bike + a rider-only sheet, seated by rider_join
            bike, r_ = v.split("_rider_"); bj = os.path.join(HERE, bike + "_bare.json"); rj = os.path.join(HERE, "rider_" + r_ + ".json")
            if not (os.path.exists(bj) and os.path.exists(rj)): continue
            ob = RJ.make(bj, rj, "ACV_k2_%s_%s" % (kind, v), col, pose="moto" if bike == "moto" else "scooter", build=VB.build, fix=FIX.get(v))
        else:
            js = os.path.join(HERE, v + ".json")
            if not os.path.exists(js): continue
            if KIND_OF[kind] == "two_wheeler" and made[kind]: continue      # a combined rider+bike hull only when no seated rider exists
            ob = VB.build(js, "ACV_k2_%s_%s" % (kind, v), col, kind=KIND_OF[kind], front_single=(kind == "auto"), tyre_r=TYRE_R.get(v))
        ob.location = (0.0, 0.0, -5000.0); ob.hide_render = True          # instanced only (like the GPT_veh_* templates)
        made[kind].append(ob.name)
for kind in KIT:
    if made[kind]: continue
    for b in BORROW.get(kind, []):
        if made.get(b):
            col = bpy.data.collections["ACV_k2_" + kind]
            for nm in made[b]: col.objects.link(bpy.data.objects[nm])
            made[kind] = ["(borrowed) " + n for n in made[b]]; break
for kind, names in made.items(): print("KIT", kind, names if names else "(none: the simple template stays)", flush=True)
try: bpy.ops.file.pack_all()
except Exception as e: print("pack:", e)
out = os.path.join(HERE, "ACV_vehicle_kit_v2_%s.blend" % time.strftime("%Y%m%d_%H%M"))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SAVED", out, flush=True)
