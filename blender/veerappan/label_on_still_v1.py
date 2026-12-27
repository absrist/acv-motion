"""small typed labels on a still, in the look of the film: python label_on_still_v1.py <in.png> <out.png> "POLICE@545@352" … (word@x@y, middle of the box)"""
from PIL import Image, ImageDraw, ImageFont
import sys, glob
F=glob.glob("C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/*pecial*lite*")[0]; f=ImageFont.truetype(F,34*3); im=Image.open(sys.argv[1]).convert("RGBA"); L=Image.new("RGBA",(im.width*3,im.height*3),(0,0,0,0)); d=ImageDraw.Draw(L)
for a in sys.argv[3:]:
    t,x,y=a.split("@"); x,y=int(x)*3,int(y)*3; b=d.textbbox((0,0),t,font=f); w,h=b[2]-b[0],b[3]-b[1]; px,py=16*3,11*3; box=(x-w/2-px,y-h/2-py,x+w/2+px,y+h/2+py); d.rounded_rectangle(box,radius=12,fill=(17,25,23,224),outline=(242,240,233,107),width=5); d.text((x-w/2-b[0],y-h/2-b[1]),t,font=f,fill=(242,240,233,255))
im.alpha_composite(L.resize(im.size,Image.LANCZOS)); im.convert("RGB").save(sys.argv[2])
