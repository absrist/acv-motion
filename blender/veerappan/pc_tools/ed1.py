import ast
p="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter4/build_ch04_s12_stream_v1.py"; s=open(p,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('((22, (.35, .7, .55), .9), (30, (.3, -.6, .5), .7), (34, (.7, .5, .45), .8), (15, (-.1, .6, .8), .8), (38, (.8, -.2, .35), .8))','((33, (.75, .55, .10), 1.0), (36, (.7, -.45, -.05), .8), (38, (.9, .1, .02), .9))')
r('.030, .007, 7)','.020, .004, 7)')
r('T.plant("ACV_wood_hero"','''for i, (k, sc_, dz) in enumerate(((36, .95, -.42), (39, 1.15, -.50))):      # leaves at the branch's end
    o = bpy.data.objects.new(f"ACV_tip_{i}", LF[5].data); C.col().objects.link(o); q = Vector(BR_[k]); o.location = (q.x + .45, q.y, q.z + dz); o.scale = (sc_, sc_ * .8, sc_ * .75); o.rotation_euler = (.1, .25, 1.1 + 2 * i)
T.plant("ACV_wood_hero"''')
r('(.70, .69, .64, 1)','(.86, .85, .81, 1)'); r('(.78, .74, .64, 1)','(.92, .88, .78, 1)')
r('log("recolour"','''lc = bpy.data.collections.new("LL_cloth"); lc.objects.link(cl); cm = mid + Vector((0, 0, -.5))
for n, at, e, sz, co in (("ACV_lantern_cloth_sun", cm + Vector((2.6, 2.8, 1.5)), E("CSUN", "150"), .7, (1.0, .74, .44)), ("ACV_lantern_cloth_fill", cm + Vector((.9, -3.2, .8)), E("CFILL", "46"), 1.4, (1.0, .92, .80))):      # the morning sun, on the cloth only
    l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.size = sz; l.color = co; o = bpy.data.objects.new(n, l); C.col().objects.link(o); o.location = at; o.rotation_euler = (cm - at).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = o.visible_glossy = False; o.light_linking.receiver_collection = lc
log("recolour"''')
r('RC.recolour(subjects=["ACV_white"], warm=[]','RC.recolour(subjects=["ACV_white"], warm=["ACV_lantern"]')
r('LOW, TOP, SK = (.50, .585, .565), (.26, .335, .34)','LOW, TOP, SK = (.40, .475, .455), (.20, .265, .27)')
r('E("EXP", ".55")','E("EXP", ".50")')
ast.parse(s); open(p,"w",encoding="utf8",newline="\n").write(s)
