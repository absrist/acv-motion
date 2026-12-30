import glob,os,sys
from PIL import Image
T,O=sys.argv[1:3]
for f in glob.glob(T+'/s_*.png'):
    i=Image.open(f).convert('RGB'); w,h=i.size; t=w*16/9
    if h>t: d=(h-t)/2; i=i.crop((0,int(d),w,int(h-d)))
    else: t=h*9/16; d=(w-t)/2; i=i.crop((int(d),0,int(w-d),h))
    i.resize((1296,2304),Image.LANCZOS).save(f'{O}/{os.path.basename(f)[:-4]}.jpg',quality=90); print(os.path.basename(f),w,h)
