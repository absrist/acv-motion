"""Volume Kammi Maadi: timed halves (Whisper words + onsets of the vocal stem) + plan.json. Run from hf-kk."""
import json
N="volume-kammi/"; out=[]
def pair(sec,a,s,b,m,e): out.extend([{"section":sec,"text":a,"start":s,"end":round(m-.05,2)},{"section":sec,"text":b,"start":m,"end":e}])
def one(sec,a,s,e): out.append({"section":sec,"text":a,"start":s,"end":e,"echo":True})
one("I","ಯಾರಪ್ಪ ಅದು?",10.55,11.5)
pair("V1a","ಹತ್ತೂವರೆ ಆಯ್ತು",28.2,"gate-u ಹಾಕಾಯ್ತು",30.05,31.2)
pair("V1b","second floor-ಅಲ್ಲಿ",31.9,"ಹಾಡು ಶುರುವಾಯ್ತು",33.6,34.9)
pair("V1c","slipper-u ಹಾಕ್ಕೊಂಡ್",35.5,"ಬಂದ್ರು ಶಾರದಮ್ಮ",36.5,38.2)
pair("V1d","ಹಿಂದೇನೇ ಬಂತು",39.4,"ಅವ್ರ ನಾಯಿ ತಿಮ್ಮ",40.75,42.0)
def pre(k,a,b,c): one(f"K{k}1","ಸ್ವಲ್ಪ ಕಮ್ಮಿ",a,a+.8); one(f"K{k}2","ಇನ್ನೂ ಕಮ್ಮಿ",b,b+.8); one(f"K{k}3","ಪೂರ್ತಿ ಕಮ್ಮಿ",c,c+.7)
pre("a",43.05,45.1,47.2); one("Ka4","ಈಗ ಸರೀನಾ aunty?",49.0,50.7)
def chorus(k,t):
    pair(f"Chorus {k}1","volume-u ಕಮ್ಮಿ ಮಾಡಿ!",t,"ಯಾಕೆ?",t+2.6,t+3.1)
    pair(f"Chorus {k}2","ನಂಗೂ ಒಂದ್ step-u",t+3.75,"ಹೇಳ್ಕೊಡಿ!",t+5.2,t+6.2)
    pair(f"Chorus {k}3","volume-u ಕಮ್ಮಿ ಮಾಡಿ!",t+7.45,"ಆಮೇಲೆ?",t+9.85,t+10.6)
    pair(f"Chorus {k}4","ಆಮೇಲೆ ಜಾಸ್ತಿ",t+11.2,"ಮಾಡಿ!",t+12.65,t+13.5)
chorus("a",52.4)
for i,t in enumerate([67.05,74.5]): one("Ja1","ಜಾಸ್ತಿ!",t,t+.9); one("Ja2","ಜಾಸ್ತಿ!",t+2.2,t+2.7); one("Ja3","ಇನ್ನೂ ಜಾಸ್ತಿ!",t+3.6,t+4.8)
pair("V2a","ಎಂಬತ್ತೆಂಟ್ರಲ್ಲಿ",97.3,"college-u ದಿನ",98.7,99.7)
pair("V2b","ಇವ್ರೇ disco queen-u",99.95,"ಅಂತೆ, ನಂಬ್ರಣ್ಣ",101.9,103.4)
pair("V2c","ಸೆರಗು ಸಿಕ್ಸಿ",104.45,"ಹೊಡೆದ್ರು ಒಂದೇ spin-u",105.7,107.4)
pair("V2d","building-u ಪೂರ್ತಿ",107.9,"ಆಯ್ತು ಅವ್ರ fan-u",109.2,110.9)
pre("b",112.05,113.9,115.75); one("Kb4","ತಿಮ್ಮ, ಬೊಗಳ್ಬೇಡ!",117.6,119.0)
chorus("b",121.2)
pair("B1","ಅಂದ್ಹಾಗೆ...",136.6,"ಬಾಡಿಗೆ ಯಾವಾಗ?",137.2,138.1)
pair("B2","aunty,",138.7,"ಹಾಡು ಮುಗೀಲಿ!",139.2,140.5)
chorus("c",142.3); chorus("d",172.4)
one("O1","ಯಾರಪ್ಪ ಅದು?",186.3,187.3); one("O2","ಯಾರಪ್ಪ ಅದು?",190.2,191.0)
json.dump(out,open(N+"lyrics.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def ph(src,start,sx,y,maxw,gap=120,fade=.4): return {"src":f"assets/img/{src}.jpg","start":start,"zoom":[1.0,1.0],"fade":fade,"sx":sx,"lyr":{"side":"left","y":y,"gap":gap,"maxw":maxw}}
D=lambda s,f=.1: ph("vol_1_disco",s,1420,96,560,168,f)
plan={"theme":"volume","title":"Volume-u ಕಮ್ಮಿ ಮಾಡಿ","duration":191.6,"lyr":{"side":"left","y":96,"gap":168,"maxw":560},
 "photos":[ph("title",0,1420,96,560),ph("vol_2_door",9.7,830,150,365,120,.12),ph("title",12.6,1420,96,560,168,.12),ph("vol_2_door",27.6,830,150,365,120),
   ph("vol_3_quiet",42.6,800,120,430,120),D(52.2),ph("title",82.8,1420,96,560),D(97.0,.4),ph("vol_3_quiet",111.5,800,120,430,120),ph("vol_3_quiet",117.4,330,120,430,120,.12),D(121.05),
   ph("vol_4_rent",135.6,1270,110,470,130,.12),ph("vol_4_rent",138.5,700,110,470,130,.12),D(142.15),ph("title",156.4,1420,96,560),D(172.2),ph("vol_2_door",186.0,830,150,365,120,.12)],
 "doodles":[],"cards":[],"endfade":.5,"mark_bottom":30,"particles":[],
 "glow":{"on":[[52.2,97],[121,134.6],[142.1,185.7]],"min":.5,"peak":.42,"css":"radial-gradient(ellipse 55% 60% at 96% 0%, rgba(255,60,160,.5), rgba(255,60,160,0) 70%), radial-gradient(ellipse 60% 50% at 6% 102%, rgba(255,180,30,.42), rgba(255,180,30,0) 70%)"},
 "short":{"start":111.6,"end":156.3,"focus":1420,"lyr_y":1000,"gap":176,"css":"#vtitle{display:none} .ly .in{font-size:130px} .chorus.r1 .in{font-size:138px} .chorus.r2 .in{font-size:178px}"}}
json.dump(plan,open(N+"plan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
