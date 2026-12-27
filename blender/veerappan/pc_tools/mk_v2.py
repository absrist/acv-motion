import sys, shutil; sys.path.insert(0, r"C:\Users\ACV\AppData\Local\Temp\claude\s\730003595288\scratchpad\am"); from edlib import *
C12 = V + "chapter12/"
# ---- S08
shutil.copyfile(C12 + "build_ch12_s08_police-line_v1.py", C12 + "build_ch12_s08_police-line_v2.py")
edit(C12 + "build_ch12_s08_police-line_v2.py", [
 ('"""CH12, S06 to S08 with people (PC, 27 Dec 2026).', '"""v2 (27 Dec, 16:30): the truck is turned. User, 15:14: "I dont think the truck was completely blocking on the road ... I think the truck was facing away from the ambulance nose". It stands at the road\'s edge in the van\'s own lane, ahead of it, its back to the van (India Today\'s drawing of Nov 2004; The Hindu: a lorry parked by the road, policemen hidden in it). For us: on the right, its nose towards us. The men are mirrored with it.\nCH12, S06 to S08 with people (PC, 27 Dec 2026).'),
 ('build_ch12_s08_police-line_v1.py -- <out.blend>', 'build_ch12_s08_police-line_v2.py -- <out.blend>'),
 ('# ---------------------------------------------------------------- the men. x, y, turn, pose, height. The aim is the van', 'lo = bpy.data.objects["ACV_lorry"]; lo.location = (E("LOX", "3.35"), E("LOY", "-1.0"), 0); lo.rotation_euler.z = math.radians(-90)      # v2: back to the van, nose to us\n# ---------------------------------------------------------------- the men. x, y, turn, pose, height. The aim is the van'),
 ('MEN = [(-1.72, -5.35, "stand_aim", 1.74), (-.98, -4.55, "kneel_aim", 1.70), (3.10, -3.3, "kneel_aim", 1.72), (3.72, -5.1, "stand_aim", 1.73), (4.75, 1.3, "stand_aim", 1.70)]', 'MEN = [(1.72, -5.35, "stand_aim", 1.74), (.98, -4.55, "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.72, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]'),
 ('cam.location = (E("CX", ".75"), E("CY", "-13.4"), E("CZ", "2.10")); look = Vector((E("LX", ".72"), 17, E("LZ", "1.30")))', 'cam.location = (E("CX", "-1.3"), E("CY", "-13.4"), E("CZ", "2.10")); look = Vector((E("LX", ".20"), 17, E("LZ", "1.30")))'),
])
print("S08 v2 written")
