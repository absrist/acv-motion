import bpy, numpy as np, sys
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); obs=[o for o in bpy.context.scene.objects if o.type=="MESH"]; P=[]
for o in obs:
    n=len(o.data.vertices); c=np.empty(n*3,np.float32); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); m=np.array(o.matrix_world); P.append(c@m[:3,:3].T+m[:3,3]); print("UV",[u.name for u in o.data.uv_layers],"mats",[m.name for m in o.data.materials])
P=np.concatenate(P); X,Y,Z=-P[:,1],P[:,0],P[:,2]-P[:,2].min()      # X forward, Y left, Z up (model size)
print("size",X.min(),X.max(),Y.min(),Y.max(),Z.max(),"n",len(P))
S=1.0
print("top line / bottom line along x")
for x in np.linspace(X.min()+.01,X.max()-.01,26):
    k=np.abs(X-x)<.006; k2=k&(np.abs(Y)<.05); print("x %.3f top %.3f bottom(|y|<.03) %.3f width %.3f..%.3f"%(x,Z[k2].max() if k2.any() else -1,Z[k&(np.abs(Y)<.02)].min() if (k&(np.abs(Y)<.02)).any() else -1,Y[k].min(),Y[k].max()))
print("legs: height, then for each of the 4 (front L, front R, hind L, hind R) centre x, half x, centre y, half y")
for z in (.01,.03,.06,.09,.12,.15,.18,.21,.24,.27,.30,.33,.36,.39,.42):
    r=[]
    for fr in (1,0):
        for lf in (1,0):
            k=(np.abs(Z-z)<.006)&((X>.02) if fr else (X<-.10))&((Y>0) if lf else (Y<0))&(X>-.452 if not fr else True)
            if k.sum()<8: r.append("   -   "); continue
            r.append("%.3f±%.3f y%.3f±%.3f"%((X[k].min()+X[k].max())/2,(X[k].max()-X[k].min())/2,(Y[k].min()+Y[k].max())/2,(Y[k].max()-Y[k].min())/2))
    print("z %.2f"%z," | ".join(r))
k=(X<-.44); print("tail region x<-.44: z",Z[k].min(),Z[k].max(),"y",Y[k].min(),Y[k].max())
for z in np.arange(.06,.85,.06):
    k=(np.abs(Z-z)<.01)&(X<-.40); print("tail? z %.2f x %.3f..%.3f y %.3f..%.3f n %d"%(z,X[k].min() if k.any() else 0,X[k].max() if k.any() else 0,Y[k].min() if k.any() else 0,Y[k].max() if k.any() else 0,k.sum()))
