"""Volume Kammi Maadi overlays: amp plate with a knob that turns down and slams back + LED ladder driven by the song's real loudness, phone volume pill,
lyrics that shrink with the music, name stickers, disco light squares, dance-step ticket, 1988 ticket, rent request.
Usage (from hf-kk): python shared/over_volume.py <page dir> [short]"""
import json,re,sys,random
d=sys.argv[1]; V="short" in sys.argv[2:]
plan=json.load(open("volume-kammi/plan.json",encoding="utf-8")); sh=plan["short"]; DUR=plan["duration"]
T0,T1=(sh["start"],sh["end"]) if V else (0.0,DUR)
LV=json.load(open("volume-kammi/level.json"))
f=lambda x:f"{x:.3f}".rstrip("0").rstrip(".")
page=open(f"{d}/index.html",encoding="utf-8").read(); body=[]; tr=[40]
def clip(i,a,b,inner,cls=""):
    s,e=max(a,T0),min(b,T1)
    if e-s<.2: return
    tr[0]+=1
    body.append(f'<div id="{i}" class="clip ov {cls}" data-start="{f(s-T0)}" data-duration="{f(e-s)}" data-track-index="{120+tr[0]}" data-in="{int(a>=T0)}" data-out="{int(b<=T1 and b<DUR)}">{inner}</div>')
# knob automation: (time, volume 0-11), eased over .28 s
KN=[(0,7),(43.05,5),(45.1,3),(47.2,1),(52.3,10),(67.0,11),(82.8,10),(97.1,7),(112.05,5),(113.9,3),(115.75,1),(121.1,10),(134.9,2),(142.2,10),(156.0,11),(185.75,2),(189.1,1)]
random.seed(7)
SQ=[(random.uniform(0,1920),random.uniform(30,900),random.uniform(12,30),random.uniform(40,120),random.uniform(0,6.28),random.choice(["#ffd9a0","#ff8fd0","#fff4e0","#ffb347"])) for _ in range(46)]
sq='<div class="sqs">'+"".join(f'<i data-x="{x:.0f}" data-v="{v:.0f}" data-p="{p:.2f}" style="top:{y:.0f}px;width:{w:.0f}px;height:{w:.0f}px;background:{c}"></i>' for x,y,w,v,p,c in SQ)+'</div>'
for n,(a,b) in enumerate([(12.6,27.6),(52.2,97.1),(121.05,134.8),(142.15,185.8)]): clip(f"sq{n}",a,b,sq,"sqw")
ticks="".join(f'<b style="transform:rotate({-135+i*24.545:.1f}deg)"></b>' for i in range(12))
clip("player",0,DUR,f'''<div class="amp"><div class="kn"><div class="tk">{ticks}</div><div class="kb" id="kb"><u></u></div></div><div class="nm"><div class="pt"><span class="an">VOLUME</span> ಕಮ್ಮಿ ಮಾಡಿ</div><div class="led" id="led">{"<i></i>"*22}</div><div class="ps"><span>KANNADA KLUB</span><span id="tnow">0:00</span></div></div><div class="vn"><span id="vn">7</span></div></div>''',"player")
spk='<svg viewBox="0 0 48 48" width="56" height="56"><path d="M6 18h8l12-10v32L14 30H6z" fill="#2a0a16"/><path id="w1" d="M31 17q6 7 0 14" fill="none" stroke="#2a0a16" stroke-width="4" stroke-linecap="round"/><path id="w2" d="M36 11q11 13 0 26" fill="none" stroke="#2a0a16" stroke-width="4" stroke-linecap="round"/></svg>'
pill=lambda k:f'<div class="pill"><u class="pf"></u><div class="spk">{spk.replace("w1","w1"+k).replace("w2","w2"+k)}</div></div>'
clip("pilla",42.7,53.6,pill("a"),"pillw"); clip("pillb",111.6,122.4,pill("b"),"pillw")
st=lambda big,small,c:f'<div class="stk {c}"><b>{big}</b><span>{small}</span></div>'
for i,t in enumerate([3.56,3.91,4.17,6.25,6.51,6.75]): clip(f"tak{i}",t,[5.4,8.9][i//3],'<div class="stk mg tkk">ಟಕ್!</div>',f"tak t{i%3}")
for i,t in enumerate([187.44,187.9,188.37]): clip(f"tko{i}",t,190.0,'<div class="stk mg tkk">ಟಕ್!</div>',f"tak d t{i%3}")
if not V:
    clip("clock",28.2,35.3,'<div class="clk"><b>10:30</b><span>PM · GATE CLOSED</span></div>',"clock")
    clip("n1",36.6,42.5,st("ಶಾರದಮ್ಮ","LANDLADY","ye"),"n1"); clip("n2",40.8,42.5,st("ತಿಮ್ಮ","SECURITY HEAD","mg"),"n2")
    clip("tick",99.9,104.3,'<div class="tkt"><div><span>COLLEGE DAY · 1988</span><b>DISCO QUEEN</b><em>ಶಾರದಮ್ಮ</em></div><s>ADMIT<br>ONE SPIN</s></div>',"tick")
    clip("fans",107.9,111.4,'<div class="tkt fn"><div><span>BUILDING FANS</span><b><i id="fan">1</i>/24 FLATS</b></div></div>',"tick")
    STEP=["ಕೈ ಮೇಲೆ","ಸೊಂಟ ಆಡ್ಸಿ","ಒಂದ್ round-u","ಮತ್ತೆ!"]
    for n,a in enumerate([82.9,156.6]):
        for i,x in enumerate(STEP*(2 if n==0 else 2)): clip(f"st{n}{i}",a+i*1.858,a+(i+1)*1.858,f'<div class="stk ye sp"><span>STEP {i%4+1}</span><b>{x}</b></div>',"step")
clip("mute",117.7,120.9,st("ತಿಮ್ಮ","BARK · OFF","mg"),"mute")
clip("rent",137.2,142.1,'<div class="rq"><div class="rh"><i>ಶಾ</i><div><b>ಶಾರದಮ್ಮ</b><span>now</span></div></div><p>ಬಾಡಿಗೆ · December</p><strong>₹18,000</strong><div class="bt"><span class="no">Pay now</span><span class="ok" id="ok">ಹಾಡು ಮುಗೀಲಿ</span></div></div>',"rent")
css='''
@font-face{font-family:"Anton";src:url("assets/fonts/Anton.ttf")}
.ov{position:absolute;z-index:70;font-family:"Anek Kannada",sans-serif;font-stretch:80%;color:#2a0a16} .an{font-family:"Anton";font-weight:400;letter-spacing:.02em}
.sqw{inset:0;z-index:33;mix-blend-mode:screen} .sqs{position:absolute;inset:0;overflow:hidden} .sqs i{position:absolute;left:0;border-radius:3px;opacity:0;filter:blur(1.2px)}
.player{left:1206px;top:902px;width:650px} .amp{display:flex;align-items:center;gap:22px;height:142px;padding:0 26px 0 22px;border-radius:20px;background:linear-gradient(180deg,#2b2327,#171114);box-shadow:inset 0 0 0 2px rgba(255,214,150,.28),0 16px 40px rgba(20,2,8,.5);color:#fff1da}
.kn{position:relative;width:112px;height:112px;flex:none} .tk{position:absolute;inset:0} .kn .tk b{position:absolute;left:54px;top:0;width:4px;height:112px} .kn .tk b:before{content:"";position:absolute;left:0;top:0;width:4px;height:12px;border-radius:2px;background:rgba(255,226,180,.55)}
.kb{position:absolute;left:18px;top:18px;width:76px;height:76px;border-radius:50%;background:radial-gradient(circle at 35% 28%,#fff6e4,#d9b98a 55%,#9a7448);box-shadow:0 6px 14px rgba(0,0,0,.6)} .kb u{position:absolute;left:34px;top:5px;width:8px;height:28px;border-radius:4px;background:#d3186c}
.nm{flex:1} .pt{font-weight:800;font-size:33px;line-height:1.3;white-space:nowrap} .pt .an{font-size:29px} .led{display:flex;gap:5px;margin:7px 0 9px} .led i{flex:1;height:20px;border-radius:3px;background:rgba(255,235,205,.13)} .ps{display:flex;justify-content:space-between;font-weight:700;font-size:15px;letter-spacing:.2em;color:rgba(255,241,218,.7);line-height:1.2} #tnow{letter-spacing:.04em;font-size:19px;font-variant-numeric:tabular-nums}
.vn{width:84px;text-align:right;font-family:"Anton";font-size:76px;line-height:1.1;color:#ffc21a}
.pillw{left:520px;top:92px} .pill{position:relative;width:96px;height:336px;border-radius:32px;background:rgba(255,241,218,.3);box-shadow:0 14px 36px rgba(20,2,8,.4);overflow:hidden} .pf{position:absolute;inset:0;background:linear-gradient(0deg,#ffc21a,#fff1da);transform-origin:50% 100%} .spk{position:absolute;left:20px;bottom:20px}
.stk{display:inline-block;padding:10px 20px 8px;border-radius:8px;box-shadow:0 10px 26px rgba(20,2,8,.4);white-space:nowrap;line-height:1.25} .stk b{display:block;font-weight:800;font-size:50px} .stk span{display:block;font-family:"Anton";font-size:20px;letter-spacing:.07em} .ye{background:#ffc21a} .mg{background:#d3186c;color:#fff7e8} .stk.tkk{font-weight:800;font-size:76px;padding:4px 24px 0;line-height:1.4}
.tak{z-index:71} .t0{left:96px;top:760px;rotate:-7deg}.t1{left:300px;top:850px;rotate:5deg}.t2{left:470px;top:740px;rotate:-3deg} .d.t0{left:92px;top:420px}.d.t1{left:210px;top:560px}.d.t2{left:110px;top:700px}
.clock{left:88px;top:430px;color:#d3186c} .clk b{display:block;font-family:"Anton";font-weight:400;font-size:150px;line-height:1.12} .clk span{font-family:"Anton";font-size:30px;letter-spacing:.06em;color:#2a0a16}
.n1{left:496px;top:26px;rotate:-4deg}.n2{left:484px;top:600px;rotate:5deg}
.tick{left:88px;top:470px;rotate:-3deg} .tkt{display:flex;background:#fff1da;border-radius:12px;box-shadow:0 14px 34px rgba(20,2,8,.45);-webkit-mask:radial-gradient(circle 13px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 13px at 100% 50%,#0000 98%,#000) right/50% 100% no-repeat} .tkt div{padding:16px 26px 12px 34px} .tkt span{display:block;font-family:"Anton";font-size:21px;letter-spacing:.08em;color:#d3186c} .tkt b{display:block;font-family:"Anton";font-weight:400;font-size:66px;line-height:1.2;white-space:nowrap} .tkt b i{font-style:normal} .tkt em{font-style:normal;font-weight:800;font-size:34px;line-height:1.3} .tkt s{text-decoration:none;font-family:"Anton";font-size:21px;line-height:1.3;border-left:4px dotted rgba(42,10,22,.4);padding:0 26px 0 18px;display:flex;align-items:center;white-space:nowrap}
.step{left:100px;top:760px;rotate:-4deg} .sp b{font-size:76px} .sp span{font-size:28px;color:#d3186c}
.mute{left:190px;top:470px;rotate:-5deg}
.rent{left:88px;top:380px;width:430px} .rq{background:#fffaf2;border-radius:28px;padding:20px 24px 22px;box-shadow:0 18px 44px rgba(20,2,8,.45)} .rh{display:flex;align-items:center;gap:14px} .rh i{font-style:normal;width:58px;height:58px;border-radius:50%;background:#d3186c;color:#fff;font-weight:800;font-size:30px;line-height:62px;text-align:center} .rh b{font-weight:800;font-size:32px;line-height:1.25;display:block} .rh span{font-size:19px;opacity:.6;display:block;line-height:1.1} .rq p{font-weight:600;font-size:28px;line-height:1.3;margin-top:10px} .rq strong{display:block;font-family:"Anek Kannada";font-weight:800;font-size:68px;line-height:1.15} .bt{display:flex;gap:12px;margin-top:8px} .bt span{flex:1;text-align:center;font-weight:700;font-size:27px;line-height:1.3;padding:12px 0 10px;border-radius:16px;white-space:nowrap} .no{background:rgba(42,10,22,.09)} .ok{background:#ffc21a}
.k1 .in{font-size:138px!important}.k2 .in{font-size:94px!important}.k3 .in{font-size:58px!important}.k4 .in{font-size:50px!important;color:#fff7e8!important;font-weight:600!important} .j1 .in{font-size:170px!important}.j2 .in{font-size:220px!important}.j3 .in{font-size:146px!important}
#mark{display:none}
'''
if V: css+='''
.player{left:70px;top:1500px;width:800px} .player .amp{zoom:1.22}
.pillw{left:70px;top:330px} .pill{zoom:1.2}
.mute{left:480px;top:925px;zoom:1.25} .rent{left:215px;top:1196px;width:650px} .k1,.k2,.k3{top:1165px!important} .tm{top:700px!important} .q1{top:890px!important} .q2{top:1016px!important} .q1 .in{font-size:104px!important} .q2 .in{font-size:124px!important}
.k1 .in{font-size:200px!important}.k2 .in{font-size:140px!important}.k3 .in{font-size:88px!important}.k4 .in{font-size:118px!important;color:#ffc21a!important;font-weight:800!important}
'''
js='''
  (function(){
    var T0=%s,DUR=%s,KN=%s,LV=%s,$=function(i){return document.getElementById(i)},q=function(s){return [].slice.call(document.querySelectorAll(s))};
    q('.ov').forEach(function(o){ var s=+o.dataset.start,u=+o.dataset.duration,c=o.firstElementChild,k=o.className;
      if(k.indexOf('sqw')>=0) return;
      if(o.dataset.in==='1'){ if(/tak|step|n1|n2|tick|mute/.test(k)) tl.fromTo(c,{opacity:0,scale:1.7},{opacity:1,scale:1,duration:.16,ease:'power3.in'},s); else tl.fromTo(c,{opacity:0,y:30},{opacity:1,y:0,duration:.35,ease:'power3.out'},s); }
      if(o.dataset.out==='1') tl.to(c,{opacity:0,duration:.14},s+u-.16);
    });
    if($('ok')) tl.fromTo('#ok',{scale:1},{scale:.88,duration:.1,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false},139.9-T0);
    var sq=q('.sqs').map(function(p){return [].slice.call(p.children)}), led=q('#led i'), pf=q('.pf'), wv=q('[id^=w1]'), wv2=q('[id^=w2]');
    var ms=function(x){x=Math.max(0,Math.floor(x));return Math.floor(x/60)+':'+(x%%60<10?'0':'')+x%%60};
    kkOnUpdate(tl,function(t){ var T=t+T0, v=KN[0][1];
      for(var i=1;i<KN.length;i++){ if(T<KN[i][0]) break; var p=Math.min(1,(T-KN[i][0])/.28); p=1-Math.pow(1-p,3); v=KN[i-1][1]+(KN[i][1]-KN[i-1][1])*p; }
      $('kb').style.transform='rotate('+(-135+v*24.545).toFixed(1)+'deg)'; $('vn').textContent=Math.round(v); $('tnow').textContent=ms(T);
      var x=T*10,a=Math.floor(x),l=(LV[Math.min(a,LV.length-1)]*(1-x+a)+LV[Math.min(a+1,LV.length-1)]*(x-a))/99; l=Math.pow(l,2.2);
      led.forEach(function(e,i){ e.style.background=(i+.5)/22<l?(i>18?'#ff3d6e':i>13?'#ffc21a':'#8fe08a'):'rgba(255,235,205,.13)'; });
      pf.forEach(function(e){e.style.transform='scaleY('+Math.max(.06,v/11).toFixed(3)+')'}); wv.forEach(function(e){e.style.opacity=v>1.5?1:0}); q('.spk path').forEach(function(e){ var c=v<2.6?'#fff1da':'#2a0a16'; if(e.id) e.style.stroke=c; else e.style.fill=c; }); wv2.forEach(function(e){e.style.opacity=v>4?1:0});
      if($('fan')) $('fan').textContent=Math.max(1,Math.min(24,Math.round(1+23*(T-108.3)/1.5)));
      sq.forEach(function(S){S.forEach(function(e){ var X=((+e.dataset.x+T*(+e.dataset.v))%%2000)-40; e.style.transform='translateX('+X.toFixed(1)+'px) skewX(-12deg)'; e.style.opacity=(.14+.5*l*Math.pow(.5+.5*Math.sin(T*2.4+(+e.dataset.p)),2)).toFixed(3); })});
      var quiet=(T>42.8&&T<52.2)||(T>111.8&&T<121.0); if($('shade')) $('shade').style.opacity=((T<9.7||(T>12.6&&T<27.6)||(T>82.8&&T<97)||(T>156.4&&T<172.2))&&!%s)?.12:1;
      if($('dimq')) $('dimq').style.opacity=quiet?(.42*(1-Math.min(v,7)/7)).toFixed(3):0; });
  })();
'''%(f(T0),f(DUR),json.dumps(KN),json.dumps(LV,separators=(",",":")),int(V))
page=page.replace("</style>",css+"</style>",1)
page=re.sub(r'<span class="w">([A-Za-z&quot;]*[A-Za-z][^<]*)</span>',r'<span class="w en">\1</span>',page)
W={"ಸ್ವಲ್ಪ":"k1","ಪೂರ್ತಿ":"k3"}
def lab(m):
    s=m.group(0)
    w=re.findall(r'<span class="w[^"]*">([^<]*)</span>',s); c=""
    if " echo" not in s:
        c={"ಅಂದ್ಹಾಗೆ...":"q1","aunty,":"q1","ಬಾಡಿಗೆ":"q2"}.get(w[0],"q2" if w[-1]=="ಮುಗೀಲಿ!" else "")
        return s.replace('class="clip ly ',f'class="clip ly {c} ',1) if c else s
    if w[-1]=="ಕಮ್ಮಿ": c=W.get(w[0],"k2")
    elif w[0] in("ಈಗ","ತಿಮ್ಮ,"): c="k4 tm" if w[0]=="ತಿಮ್ಮ," else "k4"
    elif w==["ಜಾಸ್ತಿ!"]: lab.n+=1; c="j1" if lab.n%2 else "j2"
    elif w[-1]=="ಜಾಸ್ತಿ!": c="j3"
    return s.replace(" echo",f" echo {c}",1) if c else s
lab.n=0
page=re.sub(r'<div id="ly\d+_\d+".*?</div></div>',lab,page,flags=re.S)
page=page.replace('<div id="shade"',f'<div id="dimwrap" class="clip" data-start="0" data-duration="{f(T1-T0)}" data-track-index="110" style="position:absolute;inset:0;z-index:28"><div id="dimq" style="position:absolute;inset:0;background:#12040a;opacity:0"></div></div>\n<div id="shade"',1)
page=page.replace('<div id="endwrap"',"\n".join(body)+'\n<div id="endwrap"',1).replace("  kkBuild(tl);","  kkBuild(tl);"+js,1)
open(f"{d}/index.html","w",encoding="utf-8").write(page); print("overlays",len(body),d)
