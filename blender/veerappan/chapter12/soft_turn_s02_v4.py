"""XII S02 SELAM v4 (Mac, 1 Jan 2027): v3's camera turned round from -8 to +8 px a picture within 8 pictures (217 to 225), a small tug.
Here the camera path (place, turn, lens, focus) is smoothed around picture 221; outside C-R to C+R it is exactly v3's.
  blender -b -y CH12_S02_selam_v3.blend --python soft_turn_s02_v4.py -- <out.blend or -> [C R SIGMA]"""
import bpy,sys,math
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; C,R,S=(float(x) for x in (a[1:4] or (221,45,10)))
sc=bpy.context.scene; cam=sc.camera; N=sc.frame_end; P={}
for f in range(1,N+1):
    sc.frame_set(f); m=cam.matrix_world; P[f]=(m.translation.copy(),m.to_quaternion(),cam.data.lens,cam.data.dof.focus_distance)
sc.frame_set(221); dg=bpy.context.evaluated_depsgraph_get(); m=cam.matrix_world      # a point on the van's side in the middle of the picture at the turn
ok,pt,*_=sc.ray_cast(dg,m.translation,m.to_quaternion()@Vector((0,0,-1))); print("[pt]",ok,tuple(round(x,3) for x in pt))
def smooth(f):
    d=abs(f-C)/R; s=S*math.cos(d*math.pi/2)**2 if d<1 else 0
    if s<.05: return P[f]
    k=[(g,math.exp(-.5*((g-f)/s)**2)) for g in range(max(1,int(f-4*s)-1),min(N,int(f+4*s)+1)+1)]; t=sum(w for _,w in k); q0=P[f][1]; q=Vector((0,0,0,0))
    for g,w in k: h=P[g][1]; q+=Vector(h)*(w/t)*(1 if h.dot(q0)>=0 else -1)
    return (sum((P[g][0]*(w/t) for g,w in k),Vector((0,0,0))),Quaternion(q).normalized(),sum(P[g][2]*w for g,w in k)/t,sum(P[g][3]*w for g,w in k)/t)
NEW={f:smooth(f) for f in range(1,N+1)}; ch=[f for f in NEW if (NEW[f][0]-P[f][0]).length>1e-5 or NEW[f][1].rotation_difference(P[f][1]).angle>1e-5]; print("[changed]",ch[0],ch[-1],len(ch))
from mathutils import Matrix
def px(T,f):
    c2=cam.copy(); return None
for o in (cam,cam.data): o.animation_data_clear()
pa=cam.parent; cam.parent=None; cam.rotation_mode="QUATERNION"; last=None
def run(T):
    r=[]
    for f in range(1,N+1):
        l,q,le,fo=T[f]; cam.matrix_world=Matrix.LocRotScale(l,q,None); cam.data.lens=le; bpy.context.view_layer.update(); v=w2c(sc,cam,pt); r.append((v.x*1920,-v.y*1080))
    return [(r[i+1][0]-r[i][0],r[i+1][1]-r[i][1]) for i in range(len(r)-1)]
for n,T in (("v3",P),("v4",NEW)):
    d=run(T); print("[px]",n," ".join("%d:%+.1f/%+.1f"%(i+2,x,y) for i,(x,y) in enumerate(d) if 171<=i+2<=271 and (i%3==0))); print("[max step]",n,"%.2f"%max(math.dist(d[i],d[i+1]) for i in range(170,270)))
cam.location=(0,0,0)
for f in range(1,N+1):
    l,q,le,fo=NEW[f]
    if last and q.dot(last)<0: q=-q
    last=q; cam.location=l; cam.rotation_quaternion=q; cam.data.lens=le; cam.data.dof.focus_distance=fo
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_quaternion",frame=f); cam.data.keyframe_insert("lens",frame=f); cam.data.keyframe_insert("dof.focus_distance",frame=f)
print("[far]",max((sc.frame_set(f),(cam.matrix_world.translation-NEW[f][0]).length)[1] for f in (1,100,221,300,N)), "offset at 221 %.3f m"%(NEW[221][0]-P[221][0]).length)
if out!="-": bpy.ops.wm.save_as_mainfile(filepath=out,copy=True,compress=True); print("[saved]",out)
