import sys,numpy as np
o,n=[np.load(f"{sys.argv[1]}/cam/{a}.npy") for a in sys.argv[2:4]]
L=np.linalg.norm(np.diff(o[:,1:4],axis=0),axis=1).sum(); pr=0
for i in np.linspace(0,len(n)-1,12).astype(int):
    P=np.linalg.norm(o[:,1:4]-n[i,1:4],axis=1); Q=np.degrees(2*np.arccos(np.clip(abs(o[:,4:8]@n[i,4:8]),0,1))); j=(P/L+Q/100).argmin(); print("new %4d = old %4d | off %6.1f cm %5.2f deg | lens %.1f/%.1f focus %.2f/%.2f"%(n[i,0],o[j,0],P[j]*100,Q[j],n[i,8],o[j,8],n[i,9],o[j,9]))
s=np.linalg.norm(np.diff(n[:,1:4],axis=0),axis=1)*24; print("speed m/s, 12 parts:",[round(float(x.mean()),2) for x in np.array_split(s,12)]); s=np.linalg.norm(np.diff(o[:,1:4],axis=0),axis=1)*24; print("old speed:          ",[round(float(x.mean()),2) for x in np.array_split(s,12)])
