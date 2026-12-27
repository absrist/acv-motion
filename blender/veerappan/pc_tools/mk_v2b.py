import sys, shutil; sys.path.insert(0, r"C:\Users\ACV\AppData\Local\Temp\claude\s\730003595288\scratchpad\am"); from edlib import *
C12 = V + "chapter12/"
MEN = '[(1.40, -3.6, "stand_aim", 1.74), (.46, -4.55, "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.50, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]'
edit(C12 + "build_ch12_s08_police-line_v2.py", [
 ('E("LOY", "-1.0")', 'E("LOY", "2.5")'),
 ('[(E("M0X", "1.72"), E("M0Y", "-5.35"), "stand_aim", 1.74), (E("M1X", ".98"), E("M1Y", "-4.55"), "kneel_aim", 1.70), (-3.10, -3.3, "kneel_aim", 1.72), (-3.72, -5.1, "stand_aim", 1.73), (-4.75, 1.3, "stand_aim", 1.70)]', MEN),
 ('E("CX", "-1.3")', 'E("CX", "-1.0")'), ('E("LX", ".20")', 'E("LX", ".55")')])
# ---- S06, the wait
shutil.copyfile(C12 + "build_ch12_s06_police-wait_v1.py", C12 + "build_ch12_s06_police-wait_v2.py")
edit(C12 + "build_ch12_s06_police-wait_v2.py", [
 ('"""CH12 S06 with people, the moving shot (PC, 27 Dec 2026)', '"""v2 (27 Dec, 16:35): the truck is turned (user, 15:14: "the truck was facing away from the ambulance nose"): at the road\'s edge in the van\'s own lane, its back to the van, for us on the right with its nose to us. Men, camera and driver go with it, see build_ch12_s08_police-line_v2.py.\nCH12 S06 with people, the moving shot (PC, 27 Dec 2026)'),
 ('he crosses to the left and is gone behind the lorry.', 'he crosses to the right and is gone behind the lorry.'), ('(build_ch12_s08_police-line_v1.py)', '(build_ch12_s08_police-line_v2.py)'), ('build_ch12_s06_police-wait_v1.py -- <out.blend>', 'build_ch12_s06_police-wait_v2.py -- <out.blend>'),
 ('fld = bpy.data.objects.get("ACV_fields")\n', 'lo = bpy.data.objects["ACV_lorry"]; lo.location = (3.35, 2.5, 0); lo.rotation_euler.z = math.radians(-90)      # v2: back to the van, nose to us\nfld = bpy.data.objects.get("ACV_fields")\n'),
 ('[(-1.72, -5.35, "stand_aim", 1.74), (-.98, -4.55, "kneel_aim", 1.70), (3.10, -3.3, "kneel_aim", 1.72), (3.72, -5.1, "stand_aim", 1.73), (4.75, 1.3, "stand_aim", 1.70)]', MEN),
 ('# ---------------------------------------------------------------- the driver: he comes out of the cab\'s dark side, black against his own headlights, crosses to the left and is gone behind the lorry', '# ---------------------------------------------------------------- the driver: he comes out on his side (the right one in India, left for us), black against his own headlights, crosses to the right and is gone behind the lorry'),
 ('p0, p1 = (.42, 15.8), (-4.9, 5.6)', 'p0, p1 = (E("D0X", "-.20"), E("D0Y", "15.6")), (E("D1X", "5.6"), E("D1Y", "8.6"))'),
 ('[(0, (E("CX0", ".45"), E("CY0", "-3.4"), 1.62), (.72, 17, 1.62), (.72, 13, 1.3), 0, 38), (.5, (.62, -8.6, 1.85), (.72, 17, 1.42), (.72, .5, 1.3), 0, 42), (1, (.75, -13.4, 2.10), (.72, 17, 1.30), (.75, -3.4, 1.3), 0, 45)]', '[(0, (E("CX0", "-.75"), E("CY0", "-3.0"), 1.62), (.30, 17, 1.62), (.30, 13, 1.3), 0, 38), (.5, (-.90, -8.6, 1.85), (.45, 17, 1.42), (.45, .5, 1.3), 0, 42), (1, (-1.0, -13.4, 2.10), (.55, 17, 1.30), (-.4, -3.4, 1.3), 0, 45)]')])
print("written")
