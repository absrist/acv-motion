import ast
p="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter4/build_ch04_s12_stream_v1.py"; s=open(p,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
a=s.index("for i, (k, sc_, dz) in enumerate"); b=s.index('T.plant("ACV_wood_hero"'); s=s[:a]+s[b:]
r("R0 = 1.02, .70, .078","R0 = 1.02, .70, .112")
s=s.replace("ACV_lantern_cloth_","ACV_light_cloth_"); r('warm=["ACV_lantern"]','warm=[]'); r('keep=["ACV_sun",','keep=["ACV_sun", "ACV_light",')
r('E("CSUN", "150"), .7, (1.0, .74, .44)','E("CSUN", "95"), .7, (1.0, .84, .62)'); r('E("CFILL", "46"), 1.4, (1.0, .92, .80)','E("CFILL", "40"), 1.4, (1.0, .97, .90)')
ast.parse(s); open(p,"w",encoding="utf8",newline="\n").write(s)
