from PIL import Image, ImageDraw, ImageFont
import glob
D="S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/Review sheets/People in VI to XII/"; K="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/"; ft=lambda n,s: ImageFont.truetype(glob.glob(K+n)[0],s)
T=[("8","Chapter VI","“And now everybody knows that face.”"),("9","Chapter VI","“2 days later, 1 man comes out.”"),("10","Chapter VII","“After dark, Nedumaran's group goes into the forest.”"),("11","Chapter IX","“He's just got home. There's a knock.”"),("12","Chapter IX, 1986","“They hold Veerappan in a forest guest house.”"),("13","Chapter X","“And he comes.”"),("14","Chapter XI","“Some of them are policemen.”")]
W,H,B,G=1200,675,86,24; im=Image.new("RGB",(2*W+3*G,4*(H+B)+5*G),(17,25,23)); d=ImageDraw.Draw(im); a,b=ft("*pecial*lite*",40),ft("*ourier*rime*old.ttf",30) if glob.glob(K+"*ourier*rime*old.ttf") else ft("*ourier*",30)
for i,(n,ch,q) in enumerate(T):
    x,y=G+(i%2)*(W+G),G+(i//2)*(H+B+G); p=Image.open(glob.glob(D+n+" *.png")[0]).convert("RGB").resize((W,H),Image.LANCZOS); im.paste(p,(x,y)); d.text((x+4,y+H+14),f"{n}  {ch}",font=a,fill=(255,212,154)); x0=x+4+int(d.textlength(f'{n}  {ch}',font=a))+26; z=30
    while d.textlength(q,font=ft('*ourier*rime*old.ttf' if glob.glob(K+'*ourier*rime*old.ttf') else '*ourier*',z))>x+W-x0-6: z-=1
    d.text((x0,y+H+20+(30-z)//2),q,font=ft('*ourier*rime*old.ttf' if glob.glob(K+'*ourier*rime*old.ttf') else '*ourier*',z),fill=(216,215,209))
x,y=G+W+G,G+3*(H+B+G)
for k,l in enumerate(("The 7 places outside the ambulance scene.","1 to 7 are the ambulance: see the small film.","","Always from behind, or too blurred to see a face.","Red = Veerappan. Pale = a freed man. Dark = everybody else.")): d.text((x+40,y+190+k*56),l,font=b,fill=(168,170,165))
im.save(D+"The 7 other places - overview v1.jpg",quality=92); print(im.size)
