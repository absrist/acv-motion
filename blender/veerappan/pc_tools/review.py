import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
S="C:/Users/ACV/AppData/Local/Temp/claude/s/730003595288/scratchpad/"; R="S:/ACViO/Veerappan - The Man The Forest Hid/03 Storyboard/Review sheets/"; FN="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/_kit/look-v1/fonts/CourierPrime-Bold.ttf"
def sheet(out, title, items, cols=2, w=960):
    h=w*9//16; cap=64; rows=(len(items)+cols-1)//cols; W=cols*w+(cols+1)*24; Hh=100+rows*(h+cap+16); im=Image.new("RGB",(W,Hh),(12,16,15)); d=ImageDraw.Draw(im); d.text((26,30),title,font=ImageFont.truetype(FN,44),fill=(255,196,110)); f=ImageFont.truetype(FN,29)
    for i,(p,t) in enumerate(items):
        x=24+(i%cols)*(w+24); y=100+(i//cols)*(h+cap+16); im.paste(Image.open(p).convert("RGB").resize((w,h),Image.LANCZOS),(x,y)); d.text((x+2,y+h+14),t,font=f,fill=(216,215,209))
    im.save(out,quality=92); print(out,im.size)
if __name__=="__main__":
    hd=S+"st/hd/"; st=S+"st/"; c=S+"camp/hd/"
    sheet(R+"CH04_batch_stills_sheet_v1.jpg","CHAPTER IV, 4 PLACES",[(R+"CH04_S05_meenyam-road_still_v1_first.png","1  Road to Meenyam (Mac)"),(R+"CH04_S06_boulders_still_v1.png","2  The boulders at the bend (Mac)"),(R+"CH04_S10_supreme-court_still_v1_first.png","3  Supreme Court, start (Mac)"),(st+"S12.png","4  The stream, his white cloth (PC)")])
    sheet(R+"CH05_batch_camp_stills_sheet_v1.jpg","CHAPTER V, THE CAMP",[(hd+"C01_1.png","5  Camp at night: from the stars..."),(hd+"C01_384.png","   ...down to the dead fire"),(st+"C02.png","6  The thrown blanket"),(c+"S08_1.png","7  A lantern far off, then it goes"),(hd+"C09_1.png","8  The search: 3 men, from behind"),(hd+"C09_100.png","   ...lost between the trees"),(c+"S10t.png","9  The rope (2nd picture: untied)"),(c+"S21.png","10  The same place by day, empty")])
    sheet(R+"CH05_batch_gopinatham_stills_sheet_v1.jpg","CHAPTER V, GOPINATHAM AND THE FARM",[(hd+"G12_1.png","11  Over the new houses, start"),(hd+"G12_480.png","   ...to the small temple, end"),(hd+"G13_384.png","12  Water in the village"),(hd+"G14.png","13  The small temple"),(st+"G16_1.png","14  The track out of the village, start"),(st+"G16_384.png","   ...up between the hills, end"),(st+"farm.png","15  The farm, 5 in the evening")])
