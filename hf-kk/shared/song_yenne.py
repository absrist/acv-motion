"""Yenne Hodedmele: timed halves (Whisper twice + vocal onsets, 136 BPM, bar 1.765 s) + plan.json. Run from hf-kk."""
import json
N="yenne-hodedmele/"; out=[]
def pair(sec,a,s,b,m,e): out.extend([{"section":sec,"text":a,"start":s,"end":round(m-.05,2)},{"section":sec,"text":b,"start":m,"end":e}])
def one(sec,a,s,e): out.append({"section":sec,"text":a,"start":s,"end":e,"echo":True})
pair("I1","ಲೋ...",2.65,"ಒಂದ್ round ಆಯ್ತಾ?",3.9,4.85); one("I2","ಆಯ್ತು!",5.0,6.2); pair("I3","ಹಂಗಾದ್ರೆ",9.4,"ಶುರು!",10.0,10.9)
pair("V1a","ಮೊದಲ್ನೇ round-u",35.1,"ಎಲ್ರೂ silent-u",36.64,38.3)
pair("V1b","ಎರಡ್ನೇ round-u",38.54,"ಮಂಜ president-u",40.28,42.6)
pair("V1c","ಕನ್ನಡ medium",45.68,"ನಮ್ ಶಿವು ನೋಡು",47.3,48.9)
pair("V1d","English-ಅಲ್ಲಿ",49.16,"ಕೊಡ್ತಾನೆ statement-u",50.5,52.5)
pair("V1e","ಕೆಲ್ಸ ಬಿಡ್ತೀನಿ",52.88,"ನಾಳೆ ಅಂತಾನೆ ಒಬ್ಬ",54.42,56.3)
pair("V1f","ಆ company-ನೇ",56.42,"ತಗೋತೀನಿ ಅಂತಾನೆ ಇನ್ನೊಬ್ಬ",57.56,60.3)
def pre(k,t):
    pair(f"P{k}1","ಕುಡಿಯೋಕ್ ಮುಂಚೆ",t,"ಪಾಪ, ಬಾಯೇ ಬಿಡಲ್ಲ",t+1.88,t+3.9); pair(f"P{k}2","ಕುಡಿದ್ಮೇಲೆ ಸ್ವಾಮಿ",t+4.3,"mic-ಏ ಕೊಡಲ್ಲ!",t+5.88,t+7.6)
pre("a",61.06); pre("b",135.2)
def cho(k,t,last=False):
    pair(f"Chorus {k}1","ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ",t,"ಎಲ್ರೂ ರಾಜಾನೇ",t+2.05,t+3.35)
    pair(f"Chorus {k}2","ಮುರ್ದಿರೋ chair-u",t+3.45,"ಸಿಂಹಾಸನಾನೇ",t+5.4,t+6.9)
    if last: pair(f"Chorus {k}3","ಗಾಡಿ ಮುಟ್ಬೇಡ",t+7.0,"auto-ನೇ ರಥಾನೇ",t+8.5,t+10.4); pair(f"Chorus {k}4","ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ",t+10.55,"ಎಲ್ರೂ ರಾಜಾನೇ!",t+13.5,t+16.3)
    else: pair(f"Chorus {k}3","ಜೇಬಲ್ಲಿ ಹತ್ತು",t+7.0,"ಮಾತಲ್ಲಿ ಕೋಟಿನೇ",t+8.6,t+10.4); pair(f"Chorus {k}4","ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ",t+10.6,"ಎಲ್ರೂ ರಾಜಾನೇ!",t+12.38,t+14.1)
cho("a",72.28); cho("b",146.4); cho("c",178.2,True)
def chant(k,t):
    for i in range(4):
        s=t+3.53*i; pair(f"D{k}{i}","ಎಣ್ಣೆ! ಎಣ್ಣೆ!",round(s,2),["ಸ್ವಲ್ಪ ನಿಧಾನ ಅಣ್ಣ","glass-u ಇಡೋ ಅಣ್ಣ"][i%2],round(s+1.42,2),round(s+3.45,2))
chant("a",86.5); one("H1","ಹೇಯ್!",104.05,104.7); one("H2","ಹೇಯ್!",107.55,108.3)
pair("V2a","ನಾಲ್ಕು ವರ್ಷ",113.95,"ಮಾತಾಡ್ದಿರೋ ಬಾಮೈದ",115.85,117.4); pair("V2b","ತಬ್ಕೊಂಡು ಅತ್ತು",117.49,"ನನ್ shirt-ಏ ಒದ್ದೆ ಮಾಡ್ದ",119.44,121.2)
pair("V2c","ex-ಗೆ phone",121.27,"ಮಾಡೋಕೆ ಹೊರಟ ಕುಮಾರ",122.9,125.1); pair("V2d","phone ಕಿತ್ಕೊಂಡ್ವಿ",125.27,"ಉಳೀತು ಸಂಸಾರ",127.02,128.6)
pair("V2e","auto ಅಣ್ಣಂಗೂ",128.79,"ಹೇಳ್ದ love story",130.06,131.6); pair("V2f","meter-u off ಮಾಡಿ",131.75,"ಅವ್ನೂ ಅತ್ತ ರೀ",133.58,135.1)
pair("B1","ಬೆಳಿಗ್ಗೆ ಹತ್ತು.",162.1,"ತಲೆ ಮೇಲೆ lorry.",163.0,164.4); pair("B2","ಹೆಂಡ್ತಿ ಕೇಳಿದ್ಲು",165.65,"“ರಾಜ್ರು ಎದ್ರಾ ರೀ?”",167.34,169.0)
pair("B3","ದೇವ್ರಾಣೆ ಇನ್ಮೇಲೆ",170.15,"ಮುಟ್ಟಲ್ಲ ಕಣೇ...",171.86,172.85); one("B4","ಸಾಯಂಕಾಲ ಆರು...",173.19,174.3); pair("B5","ಅದೇ table-u!",174.7,"ಅದೇ chair-u!",175.98,177.6)
chant("b",195.9)
pair("O1","ಲೋ auto...",215.04,"ಅರಮನೆಗೆ ಬಿಡಪ್ಪ.",217.49,220.1)
out.sort(key=lambda x:x["start"])
json.dump(out,open(N+"lyrics.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def ph(src,start,sx,y=42,maxw=600,gap=128,fade=.1): return {"src":f"assets/img/{src}.jpg","start":start,"zoom":[1.0,1.0],"fade":fade,"sx":sx,"lyr":{"side":"left","y":y,"gap":gap,"maxw":maxw}}
R=lambda s,sx=1300,f=.1: ph("yenne_1_raja",s,sx,20,600,132,f)
T=lambda s,f=.06: ph("title",s,1300,42,600,128,f)
S=lambda s,f=.1: ph("yenne_2_silent",s,1345,14,610,118,f)
A=lambda s: ph("yenne_3_auto",s,1130,70,384,236,.1)
M=lambda s: ph("yenne_4_morning",s,1300,60,620,112,.12)
# the painted sign buzzes on and off with the first beats: raja (sign off) <-> title (sign on)
plan={"theme":"yenne","title":"ಎಣ್ಣೆ ಹೊಡೆದ್ಮೇಲೆ","duration":221.8,"lyr":{"side":"left","y":42,"gap":128,"maxw":600},
 "photos":[R(0,1300,0),T(.49),R(.93,1300,.04),T(1.15),S(2.45),R(9.3),T(11.49),R(11.94,1300,.04),T(12.38),S(34.6,.2),R(38.45),S(60.95),R(65.3),R(76,1080,.02),T(108.6),A(113.4),S(135.1),R(139.45),M(161.2),S(173.1),R(174.65),A(185.15),R(188.72),T(211.6),A(214.9)],
 "doodles":[],"cards":[],"endfade":1.2,"mark_bottom":30,"particles":[],
 "glow":{"on":[[11.5,34.4],[72.2,113],[146.3,161],[178.1,185],[188.7,212]],"min":.5,"peak":.4,"css":"radial-gradient(ellipse 50% 60% at 0% 0%, rgba(255,60,190,.5), rgba(255,60,190,0) 70%), radial-gradient(ellipse 50% 45% at 80% 0%, rgba(255,150,30,.4), rgba(255,150,30,0) 70%)"},
 "short":{"start":34.75,"end":90.0,"focus":1300,"lyr_y":772,"gap":168,"css":"#vtitle{display:none}"}}
json.dump(plan,open(N+"plan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
