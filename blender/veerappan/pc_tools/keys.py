import bpy, sys
sys.path.insert(0,"C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures")
import walk3d as W
sc=bpy.context.scene; say=lambda *a: print("[k]",*a,flush=True)
def span(o,ad,what):
    if not ad or not ad.action: return
    for fc in W.curves(ad.action):
        ks=[(kp.co[0],kp.co[1]) for kp in fc.keyframe_points]; mv=[k for i,k in enumerate(ks) if i and abs(k[1]-ks[i-1][1])>1e-4]
        if mv: say(o,what,fc.data_path,fc.array_index,"keys",len(ks),"moves from",round(ks[max(0,[i for i,k in enumerate(ks) if k==mv[0]][0]-1)][0]),"to",round(mv[-1][0]),"values",round(ks[0][1],2),"->",round(ks[-1][1],2))
for o in bpy.data.objects:
    if o.animation_data: span(o.name,o.animation_data,"obj")
    if o.type=="LIGHT" and o.data.animation_data: span(o.name,o.data.animation_data,"light")
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: span(m.name,m.node_tree.animation_data,"mat")
