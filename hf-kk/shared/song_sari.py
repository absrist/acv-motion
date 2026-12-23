"""Sari Andlu: timed halves (from Whisper words + ear-check pieces of the vocal stem) + plan.json. Run from hf-kk."""
import json
N="sari-andlu/"; out=[]
def pair(sec,a,s,b,m,e): out.extend([{"section":sec,"text":a,"start":s,"end":round(m-.05,2)},{"section":sec,"text":b,"start":m,"end":e}])
def one(sec,a,s,e): out.append({"section":sec,"text":a,"start":s,"end":e,"echo":True})
pair("V1a","ಮೇಲ್ಗಡೆ ಮನೇಲಿ",32.9,"ವಿದ್ಯಾ ಹಾಡ್ತಾಳೆ",34.6,36.2)
pair("V1b","ಕೆಳ್ಗಡೆ ನಾನು",38.1,"beat-u ಮಾಡ್ತಾ ಇದ್ರೆ",39.1,40.8)
pair("V1c","ಅವ್ಳ್ ಸ ರಿ ಗ ಮ",41.4,"ಕಿಟಕೀಲಿ ಬಂತು",43.1,44.8)
pair("V1d","ನನ್ beat-u ಕೇಳ್ತಾ",46.6,"ಅಲ್ಲೇ ನಿಂತು",47.9,49.2)
pair("P1","ಮೆಟ್ಲು ಹತ್ತಿ ಹೋದೆ",50.9,"bell-u ಒತ್ತಿದೆ",53.7,55.0)
pair("P2","ನಿಮ್ ಹಾಡು, ನನ್ track-u",55.6,"ಸೇರಿಸ್ಲಾ?",57.5,58.7)
def drop(k,t):
    W=[("ಸರಿ! ಸರಿ!","ಸರಿ ಅಂದ್ಲು"),("ಸರಿ! ಸರಿ!","ನಕ್ಬಿಟ್ಲು"),("ಸ ರಿ, ಸ ರಿ","ಸರಿ ಅಂದ್ಲು"),("ಗ ಮ ಪ","ಕುಣಿದ್ಬಿಟ್ಲು")]
    for i,((a,b),(s,m,e)) in enumerate(zip(W,t)): pair(f"Chorus {k}{i}",a,s,b,m,e)
drop("a",[(59.1,61.3,62.5),(62.6,63.5,64.6),(64.8,65.9,67.0),(67.1,68.0,69.1)])
drop("b",[(69.3,70.9,71.7),(71.8,72.8,73.7),(73.8,74.8,75.8),(76.0,76.9,78.3)])
pair("V2a","ಅವ್ರಪ್ಪ ಬಂದ್ರು",87.1,"ಕೈಯಲ್ಲಿ coffee",89.0,90.7)
pair("V2b","\"ಏನಪ್ಪ ಇದು?\" ಅಂದ್ರು",91.5,"ನಾನ್ ಅಂದೆ \"sorry\"",93.3,95.0)
pair("V2c","ಹತ್ತು second-u",95.3,"ತಲೆ ಆಡ್ಸಿದ್ರು",96.9,99.0)
pair("V2d","\"Bass-u ಸ್ವಲ್ಪ",99.9,"ಜಾಸ್ತಿ ಮಾಡು\" ಅಂದ್ರು!",101.8,103.6)
drop("c",[(104.3,106.5,107.3),(107.4,108.3,108.9),(109.0,110.4,111.1),(111.2,111.9,113.0)])
pair("B1 Female","ಹನ್ನೆರಡ್ ವರ್ಷ",113.4,"ಕಲ್ತಿದ್ ರಾಗ",115.3,116.3)
pair("B2 Female","ಹನ್ನೆರಡ್ ಗಂಟೆಗ್",116.4,"ಹೊರಗ್ ಬಂತೀಗ",117.6,118.3)
pair("B3 Female","ಇನ್ನೊಂದ್ ಸಲ?",118.5,"ಸರಿ.",121.9,122.8)
drop("d",[(123.2,124.6,125.4),(125.5,126.2,127.1),(127.4,129.1,129.8),(129.9,130.6,132.0)])
drop("e",[(147.0,150.0,151.0),(151.8,152.8,153.6),(154.6,156.0,156.8),(156.95,157.55,159.2)])
one("Chorus z","ಕುಣಿದ್ಬಿಟ್ಲು",166.6,168.2)
json.dump(out,open(N+"lyrics.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
def ph(src,start,sx,y,maxw,gap=120,fade=.6): return {"src":f"assets/img/{src}.jpg","start":start,"zoom":[1.0,1.0],"fade":fade,"sx":sx,"lyr":{"side":"left","y":y,"gap":gap,"maxw":maxw}}
D=lambda s,f=.12: ph("sari_3_dance",s,1300,150,610,142,f)
plan={"theme":"sari","title":"ಸರಿ ಅಂದ್ಲು","duration":168.9,"lyr":{"side":"left","y":150,"gap":130,"maxw":610},
 "photos":[ph("title",0,1300,150,600),ph("sari_1_balcony",24.6,1370,96,520,112,.8),ph("sari_2_door",50.2,1330,170,480,112,.6),D(59.05),ph("sari_4_dad",86.5,760,110,620,122,.5),ph("sari_4_dad",95.1,1540,110,620,122,.12),
   D(104.0),ph("sari_5_midnight",113.1,1300,120,400,108,.8),D(123.1),ph("title",132.2,1300,150,600,130,.4),D(146.4,.4)],
 "doodles":[],"cards":[],"endfade":1.2,"mark_bottom":30,
 "particles":[{"kind":"dust","n":26,"on":[[0,59],[86.4,104],[113.1,123],[132.2,146.4]]},{"kind":"confetti","n":44,"on":[[59.05,78.5],[104.0,113.0],[123.1,132.2],[146.4,160]]}],
 "glow":{"on":[[59.0,86.3],[104,113],[123.1,168]],"min":.55,"peak":.34,"css":"radial-gradient(ellipse 55% 60% at 92% 0%, rgba(255,170,40,.5), rgba(255,170,40,0) 70%), radial-gradient(ellipse 60% 50% at 10% 105%, rgba(0,190,170,.4), rgba(0,190,170,0) 70%)"},
 "short":{"start":86.9,"end":131.9,"focus":1300,"lyr_y":1010,"gap":142,"css":"#vtitle{display:none} #ly14_0,#ly15_0{top:215px!important} #ly14_1,#ly15_1{top:357px!important} .ly .in{font-size:104px} .chorus.r1 .in,.chorus.r2 .in{font-size:140px}"}}
json.dump(plan,open(N+"plan.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
