# vs.py "name:u,n,h,turn,pitch,lens;..." -> UL_VIEWS in world terms. u, n = place in the building's own measures, turn = degrees to the right of looking straight at the front
import sys,math
out=[]
for v in sys.argv[1].split(";"):
    k,q=v.split(":"); u,n,h,t,p,l=[float(x) for x in q.split(",")]; x=-3180.55+u*.6919+n*.7220; y=-368.58+u*.7220-n*.6919; out.append(f"{k}:{x:.1f},{y:.1f},{h:.2f},{(313.78+t)%360:.2f},{p},{l}")
print(";".join(out))
