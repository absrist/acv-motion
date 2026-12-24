from PIL import Image; import os, sys
N=["s02_verandah","s03_forest-road","s06_mmhills","s08_jail-wall","s09_door","s13_court","s14_bench"]; suf=sys.argv[1]; w,h=int(sys.argv[2]),int(sys.argv[3]); im=Image.new("RGB",(2*w,4*h))
for i,n in enumerate(N):
    f=f"{n}_v1{suf}.png"
    if os.path.exists(f): im.paste(Image.open(f).convert("RGB").resize((w,h)),(w*(i%2),h*(i//2)))
im.save(sys.argv[4],quality=92)
