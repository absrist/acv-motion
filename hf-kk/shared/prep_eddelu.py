import glob,os,sys
from PIL import Image
T,O=sys.argv[1:3]
for f in glob.glob(T+'/[!s]*.png'):
    n=os.path.basename(f)[:-4]; o=f'{O}/{n}.jpg'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f): continue
    i=Image.open(f).convert('RGB'); w,h=i.size; t=w*9/16
    if h>t: d=(h-t)/2; i=i.crop((0,int(d),w,int(h-d)))
    else: t=h*16/9; d=(w-t)/2; i=i.crop((int(d),0,int(w-d),h))
    i.resize((2304,1296),Image.LANCZOS).save(o,quality=90)
