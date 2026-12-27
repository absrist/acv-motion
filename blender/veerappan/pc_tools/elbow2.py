import bpy, sys, numpy as np
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; sys.path[:0]=[V+"figures",V+"chapter12",V+"flashback",V]
import pose3d as PO
col=bpy.data.collections.new("t"); bpy.context.scene.collection.children.link(col)
SIT = dict(lean=-7, Lfoot=(-.06, .05, .064), Rfoot=(.06, .05, .064)); PO.POSES["wheel"] = dict(SIT, turn=0, head=(0, 0, 4), Rhand=(.088, .300, .640), Relbow=(.7, -.1, -1), Rgrip=(-.3, .8, .4), Lhand=(-.092, .300, .640), Lelbow=(-.7, -.1, -1), Lgrip=(.3, .8, .4)); PO.POSES["lap"] = dict(SIT, turn=0, head=(0, 0, 3), Rhand=(.035, .200, .520), Relbow=(.9, -.3, -.6), Rgrip=(-.8, .4, -.2), Lhand=(-.040, .185, .505), Lelbow=(-.9, -.3, -.6), Lgrip=(.8, .4, -.2))
import bmesh
for how in ("wheel","lap"):
    f=PO.cop("ACV_"+how,how,height=1.7,look="police",coll=col,gun=False,hat=False); o=next(q for q in bpy.data.objects if q.name==f"ACV_{how}_body"); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.0006); b.verts.ensure_lookup_table()
    c=np.array([v.co for v in b.verts]); print("[e]",how,"joints",{k:f[k][:] if hasattr(f[k],"__len__") else f[k] for k in f.keys()} )
    for z0 in np.arange(.36,.56,.02):
        w=c[(c[:,2]>=z0)&(c[:,2]<z0+.02)]; r=[]
        h,ed=np.histogram(w[:,0],bins=np.arange(-.14,.15,.02)); print("[e]  z %.2f"%z0," ".join("%4d"%q for q in h), "| y at x>.09: %s  at x<-.09: %s"%tuple((("%.3f..%.3f"%(w[s,1].min(),w[s,1].max())) if s.any() else "-") for s in (w[:,0]>.09,w[:,0]<-.09)))
    b.free()
