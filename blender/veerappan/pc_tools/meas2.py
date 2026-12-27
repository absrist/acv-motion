import sys,bpy,numpy as np
from mathutils import Vector
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/figures"; sys.path.insert(0,V); import people3d as PP, pose3d as PO
bpy.ops.wm.read_factory_settings(use_empty=True)
f=PO.cop("t","stand_aim",height=1.0); bpy.context.view_layer.update()
g=lambda o: np.array([list(o.matrix_world@v.co) for v in o.data.vertices])
r=g(bpy.data.objects["t_rifle"]); piv=np.array(bpy.data.objects["t_turn"].matrix_world.inverted())
loc=lambda a:(np.column_stack([a,np.ones(len(a))])@piv.T)[:,:3]
r=loc(r); B=np.array(PO.B); d=np.array(PO.DIR); side=np.array([d[1],-d[0],0]); k=(r-B)@d; s=(r-B)@side; z=r[:,2]-B[2]
for a in np.arange(.15,.60,.05): m=(k>a)&(k<a+.05); print("RIFLE k %.2f"%a,"side %.3f..%.3f"%(s[m].min(),s[m].max()),"z %.3f..%.3f"%(z[m].min(),z[m].max()),int(m.sum()))
me=PP.load("leader-olive"); a=np.array([list(v.co) for v in me.vertices]); G=PO.weights("leader-olive",me); names=[b[0] for b in PO.BONES]
for h in ("Lha","Rha"):
    q=a[G[:,names.index(h)]>.6]; J=PO.REST["leader-olive"][h[0]+"W"]; print("HAND",h,"n",len(q),"from wrist: x",np.round([q[:,0].min()-J[0],q[:,0].max()-J[0]],3),"y",np.round([q[:,1].min()-J[1],q[:,1].max()-J[1]],3),"z",np.round([q[:,2].min()-J[2],q[:,2].max()-J[2]],3))
hd=a[(a[:,2]>.86)]; print("HEAD y",hd[:,1].min().round(3),hd[:,1].max().round(3),"x",hd[:,0].min().round(3),hd[:,0].max().round(3))
for zz in (.87,.885,.90,.915,.93,.945,.96): q=a[abs(a[:,2]-zz)<.006]; print("HEAD z",zz,"x",q[:,0].min().round(3),q[:,0].max().round(3),"y",q[:,1].min().round(3),q[:,1].max().round(3))
