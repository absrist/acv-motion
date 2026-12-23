"""Yenne Hodedmele overlays: the bar bill is the player (items print as the song goes, barcode = the song's real loudness, POCKET stays 10, TALK runs to a crore),
round card, brass name plate, live news strip, resignation mail, takeover bid, words-per-minute meter, neon crowns on every head, throne label, slow sign,
call to the ex, auto meter, morning clock, promise slip that expires at 6 PM, ride card.
Usage (from hf-kk): python shared/over_yenne.py <page dir> [short]"""
import json,re,sys
d=sys.argv[1]; V="short" in sys.argv[2:]; S="yenne-hodedmele/"
plan=json.load(open(S+"plan.json",encoding="utf-8")); sh=plan["short"]; DUR=plan["duration"]
T0,T1=(sh["start"],sh["end"]) if V else (0.0,DUR)
LV=json.load(open(S+"level.json")); BT=json.load(open(S+"beats.json"))["beats"]
f=lambda x:f"{x:.3f}".rstrip("0").rstrip(".")
page=open(f"{d}/index.html",encoding="utf-8").read(); body=[]; tr=[40]
def clip(i,a,b,inner,cls="",style=""):
    s,e=max(a,T0),min(b,T1)
    if e-s<.2: return
    tr[0]+=1
    body.append(f'<div id="{i}" class="clip ov {cls}" data-start="{f(s-T0)}" data-duration="{f(e-s)}" data-track-index="{120+tr[0]}" data-in="{int(a>=T0)}" data-out="{int(b<=T1 and b<DUR)}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{inner}</div>')
# ---- the bill
IT=[(2.7,"TABLE FOR 5","1"),(5.0,"ROUND 1","5"),(35.1,"SILENCE","5"),(38.5,"ROUND 2","5"),(40.3,"PRESIDENT","1"),(49.2,"ENGLISH","FULL"),(52.9,"RESIGNATION","1"),(56.5,"COMPANY","1"),
    (67.1,"MIC, NOT RETURNED","1"),(74.4,"KINGS","5"),(77.7,"THRONE, BROKEN","1"),(114.0,"BROTHER-IN-LAW","1"),(117.5,"TEARS","LARGE"),(121.3,"CALL TO EX","0"),(128.8,"LOVE STORY","1"),(133.6,"DRIVER, CRYING","1"),
    (141.1,"MIC, AGAIN","1"),(148.5,"KINGS, AGAIN","5"),(163.0,"HEADACHE","1"),(170.2,"PROMISE","1"),(174.7,"SAME TABLE","1"),(176.0,"SAME CHAIR","1"),(186.7,"CHARIOT (AUTO)","1"),(215.0,"DROP TO PALACE","1")]
rows="".join(f'<li data-t="{t}"><span>{n}</span><em>{q}</em></li>' for t,n,q in IT)
bars="".join(f'<i data-k="{(i*37)%11/10:.1f}" style="width:{[3,6,4,8,3,5][i%6]}px"></i>' for i in range(44))
clip("player",0,DUR,f'''<div class="bill"><div class="bh"><b>KANNADA KLUB BAR</b><span>TABLE 4 <u id="tnow">0:00</u></span></div><div class="bw"><ul id="items">{rows}</ul></div><div class="bt"><div>POCKET<b>&#8377;10</b></div><div class="tk1">TALK<b>&#8377;<u id="talk">10</u></b></div></div><div class="bc" id="bc">{bars}</div></div>''',"player")
# ---- story cards (one at a time, on the table)
card=lambda k,a,b,h,c="": clip(k,a,b,h,"cd "+c)
rc=lambda n:f'<div class="tent"><span>ROUND</span><b>{n}</b></div>'
card("r0",5.0,9.3,rc(1),"tentw"); card("r1",35.1,38.42,rc(1),"tentw"); card("r2",38.54,45.5,rc(2),"tentw")
card("plate",40.28,45.5,'<div class="plate"><b>MANJA</b><span>PRESIDENT, TABLE 4</span></div>',"platew")
card("news",47.3,52.7,'<div class="news"><div class="nr"><i></i>LIVE</div><div class="nt"><b>SHIVU SPEAKS ENGLISH</b><span><q id="nq"></q></span></div></div>',"newsw")
card("mail",52.88,56.35,'<div class="mail"><p>To <b>BOSS</b></p><p>Subject <b>I QUIT</b></p><div class="mb"><span id="snd">SEND</span><em id="tom">TOMORROW</em></div></div>',"mailw")
card("bid",56.42,60.9,'<div class="bid"><span>TAKEOVER BID</span><b>THE WHOLE COMPANY</b><p><i id="gr"></i>&#8377;10 + 1 PLATE KABAB</p></div>',"bidw")
wp=lambda k:f'<div class="wpm"><b id="wnum{k}">0</b><span>WORDS<br>PER MINUTE</span><em id="mk{k}">MIC FREE</em></div>'
card("wpa",61.06,72.2,wp("a"),"wpmw"); card("wpb",135.2,146.3,wp("b"),"wpmw")
slow='<div class="sign"><b>SLOW</b><span>ನಿಧಾನ</span></div>'
gls='<svg class="gl" viewBox="0 0 160 200"><path d="M22 20 L36 180 L124 180 L138 20 Z" class="g0"/><path d="M29 96 L36 176 L124 176 L131 96 Z" class="g1"/><path d="M80 -6 V66 M56 44 L80 70 L104 44" class="g2"/></svg>'
for k,t in (("a",86.5),("b",195.9)):
    for i in range(4): card(f"sg{k}{i}",t+3.53*i+1.42,t+3.53*(i+1)-.06,[slow,gls][i%2],"signw")
card("last",113.95,117.44,'<div class="chat"><span>BROTHER-IN-LAW</span><b>LAST SPOKE</b><p>4 YEARS AGO</p></div>',"sidew")
card("wet",117.49,121.2,'<div class="chat"><span>MY SHIRT</span><b><u id="wetn">0</u>% WET</b><div class="wb"><i id="wetb"></i></div></div>',"sidew")
card("ex",121.27,128.7,'<div class="phone"><div class="pa">EX</div><b>DO NOT CALL</b><span id="phs">CALLING...</span><i id="phb"></i></div>',"sidew")
card("meter",128.79,135.05,'<div class="mtr"><span>AUTO METER</span><b id="mtr">30.00</b><em id="mts">FARE</em></div>',"sidew")
card("clk",162.1,169.9,'<div class="clk"><b>10:00</b><span>AM, ON THE SOFA</span><em id="lor">LOAD ON HEAD: 1 LORRY</em></div>',"mornw")
card("prom",170.15,173.05,'<div class="prom"><span>PROMISE No. 47</span><b>NEVER AGAIN</b><p>VALID TILL 6 PM</p></div>',"mornw")
card("exp",173.19,174.6,'<div class="prom"><span>PROMISE No. 47</span><b>NEVER AGAIN</b><p>VALID TILL 6 PM</p><s>EXPIRED</s></div>',"expw")
card("auto",185.2,188.65,'<div class="road"><b>DRANK?</b><span>TAKE THE AUTO</span></div>',"sidew")
card("ride",215.04,DUR,'<div class="ride"><p><i class="o1"></i>TABLE 4</p><p><i class="o2"></i>PALACE<span>2BHK, 3RD FLOOR</span></p></div>',"sidew")
# ---- neon crowns over the heads in the big picture
HEAD=[(262,428,168,-10,"p"),(548,372,156,4,"a"),(884,72,150,-8,"p"),(1842,296,170,10,"a")]
def crowns(k,a,b,t):
    for i,(x,y,w,r,c) in enumerate(HEAD):
        if V:
            sx=1080; X,Y,W=540+(x-sx)*1.7778,y*1.7778,w*1.7778
            if X<60 or X>1020: continue
            a2,b2=max(a,76.0),b
        else: X,Y,W,a2,b2=x,y,w,a,b
        clip(f"cr{k}{i}",max(a2,t+.22*i),b2,'<svg class="crn '+c+'" viewBox="-10 -14 220 130"><path d="M12 104 L4 22 L56 62 L100 2 L144 62 L196 22 L188 104 Z"/><path d="M22 86 H178"/></svg>',"crw",f"left:{X-W/2:.0f}px;top:{Y-W*.42:.0f}px;width:{W:.0f}px;rotate:{r}deg")
crowns("a",74.33,108.55,74.33); crowns("b",148.45,161.1,148.45); crowns("c",180.25,185.1,180.25); crowns("d",188.8,211.55,188.8)
for k,a,b in (("a",77.68,86.45),("b",151.8,160.6),("c",183.6,185.1)):
    if not V: clip("thr"+k,a,b,'<div class="thr"><b>THRONE</b><span>PLASTIC, ONE ARM GONE</span></div>',"thrw")
css='''
@font-face{font-family:"Bungee";src:url("assets/fonts/Bungee.ttf")} @font-face{font-family:"Google Sans";src:url("assets/fonts/GoogleSans.ttf");font-weight:400 700}
.ov{position:absolute;z-index:70;font-family:"Bungee","Anek Kannada",sans-serif;font-weight:400;color:#2a1020;line-height:1.15} .ov u{text-decoration:none} .ov em{font-style:normal} .ov b{font-weight:400}
.player{left:1196px;top:716px;width:404px;height:364px;overflow:hidden} .bill{height:380px;background:#fbf4e6;padding:18px 24px 0;box-shadow:0 18px 44px rgba(10,0,8,.55);clip-path:polygon(0 8px,2.5% 0,5% 8px,7.5% 0,10% 8px,12.5% 0,15% 8px,17.5% 0,20% 8px,22.5% 0,25% 8px,27.5% 0,30% 8px,32.5% 0,35% 8px,37.5% 0,40% 8px,42.5% 0,45% 8px,47.5% 0,50% 8px,52.5% 0,55% 8px,57.5% 0,60% 8px,62.5% 0,65% 8px,67.5% 0,70% 8px,72.5% 0,75% 8px,77.5% 0,80% 8px,82.5% 0,85% 8px,87.5% 0,90% 8px,92.5% 0,95% 8px,97.5% 0,100% 8px,100% 100%,0 100%)}
.bh b{display:block;font-size:26px;white-space:nowrap;letter-spacing:.01em} .bh span{display:flex;justify-content:space-between;font-size:17px;color:#8a5a70;border-bottom:3px dashed rgba(42,16,32,.35);padding:3px 0 9px} .bh u{font-variant-numeric:tabular-nums}
.bw{height:96px;overflow:hidden;position:relative;margin-top:6px} .bw ul{list-style:none;position:absolute;left:0;right:0;top:0} .bw li{height:32px;display:flex;justify-content:space-between;font-size:20px;line-height:32px;white-space:nowrap}
.bt{display:flex;justify-content:space-between;border-top:3px dashed rgba(42,16,32,.35);padding-top:8px;font-size:15px;color:#8a5a70} .bt b{display:block;font-size:27px;color:#2a1020;line-height:1.1;font-family:"Bungee","Google Sans",sans-serif} .tk1{text-align:right} .tk1 b{color:#d4148c}
.bc{display:flex;align-items:flex-end;gap:3px;height:58px;margin-top:8px;overflow:hidden} .bc i{flex:none;height:58px;background:#2a1020;transform-origin:50% 100%}
.cd{left:66px;top:838px} .tent{background:#fbf4e6;padding:14px 26px 12px;text-align:center;box-shadow:0 14px 34px rgba(10,0,8,.5);border-bottom:10px solid #e0168f} .tent span{display:block;font-size:26px} .tent b{display:block;font-size:112px;line-height:1;color:#e0168f}
.platew{left:276px;top:920px} .plate{background:linear-gradient(180deg,#f7dc94,#c79234);padding:14px 30px 12px;border-radius:6px;box-shadow:0 14px 30px rgba(10,0,8,.5),inset 0 0 0 3px rgba(90,50,0,.35)} .plate b{display:block;font-size:46px} .plate span{font-size:20px;white-space:nowrap}
.newsw{top:900px} .news{display:flex;box-shadow:0 14px 34px rgba(10,0,8,.5);width:960px} .nr{background:#e0162f;color:#fff;font-size:32px;padding:0 26px;display:flex;align-items:center;gap:12px} .nr i{width:16px;height:16px;border-radius:50%;background:#fff} .nt{background:#fbf4e6;flex:1;padding:14px 24px 12px} .nt b{display:block;font-size:38px;white-space:nowrap} .nt span{display:block;font-size:25px;color:#e0162f;height:32px;white-space:nowrap} .nt q{quotes:none}
.mailw{top:810px} .mail{background:#fffdf8;border-radius:18px;width:470px;padding:18px 26px 20px;box-shadow:0 14px 34px rgba(10,0,8,.5)} .mail p{font-size:22px;color:#8a5a70;border-bottom:2px solid rgba(42,16,32,.14);padding:6px 0 8px} .mail p b{font-size:32px;color:#2a1020;margin-left:10px} .mb{display:flex;align-items:center;gap:18px;margin-top:16px} .mb span{background:#e0168f;color:#fff;font-size:27px;padding:10px 26px;border-radius:30px} .mb em{font-size:27px;color:#e0168f}
.bidw{top:836px} .bid{background:#14361f;color:#eafff0;padding:18px 28px 16px;box-shadow:0 14px 34px rgba(10,0,8,.5)} .bid span{font-size:23px;color:#7df0a2} .bid b{display:block;font-size:46px;white-space:nowrap} .bid p{font-size:28px;color:#ffd98a;font-family:"Bungee","Google Sans",sans-serif;white-space:nowrap}
.wpmw{top:862px} .wpm{display:flex;align-items:center;gap:20px;background:rgba(24,6,20,.92);color:#ffd98a;padding:12px 28px 10px;box-shadow:0 14px 34px rgba(10,0,8,.5)} .wpm b{font-size:92px;width:236px;text-align:right;line-height:1;font-variant-numeric:tabular-nums} .wpm span{font-size:23px;line-height:1.2;white-space:nowrap} .wpm em{font-size:27px;color:#ff8fdc;border-left:3px solid rgba(255,143,220,.4);padding-left:20px;white-space:nowrap}
.signw{top:812px;left:80px} .sign{width:226px;height:226px;border-radius:50%;background:#fff;border:24px solid #e0162f;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 14px 34px rgba(10,0,8,.5)} .sign b{font-size:44px} .sign span{font-size:36px;font-weight:700;line-height:1.1} .gl{width:190px;height:236px;overflow:visible;filter:drop-shadow(0 0 10px rgba(255,140,20,.9)) drop-shadow(0 0 26px rgba(255,110,0,.7))} .gl path{fill:none;stroke:#ffd98a;stroke-width:8;stroke-linejoin:round;stroke-linecap:round} .gl .g1{fill:rgba(255,170,40,.55);stroke:none} .gl .g2{stroke:#ff8fdc}
.crw{z-index:52} .crn{width:100%;display:block;overflow:visible} .crn path{fill:none;stroke-width:9;stroke-linejoin:round;stroke-linecap:round} .crn.a{filter:drop-shadow(0 0 7px rgba(255,130,10,1)) drop-shadow(0 0 22px rgba(255,110,0,.8))} .crn.a path{stroke:#ffe2a4} .crn.p{filter:drop-shadow(0 0 7px rgba(255,30,170,1)) drop-shadow(0 0 22px rgba(255,0,150,.8))} .crn.p path{stroke:#ffc9ef}
.thrw{left:1644px;top:958px} .thr{background:#fbf4e6;padding:12px 18px 10px;box-shadow:0 12px 28px rgba(10,0,8,.5)} .thr b{display:block;font-size:30px} .thr span{font-size:15px;white-space:nowrap;color:#8a5a70}
.sidew{left:52px;top:650px;width:340px} .chat{background:#fbf4e6;padding:18px 24px 16px;box-shadow:0 14px 34px rgba(0,0,0,.5)} .chat span{font-size:20px;color:#8a5a70} .chat b{display:block;font-size:35px;white-space:nowrap} .chat p{font-size:35px;color:#e0168f;white-space:nowrap} .wb{height:26px;background:rgba(42,16,32,.12);margin-top:10px;overflow:hidden} .wb i{display:block;height:26px;background:#3aa0ff;transform-origin:0 50%}
.phone{background:#1b1420;color:#fff;border-radius:34px;padding:26px 20px 24px;text-align:center;box-shadow:0 14px 34px rgba(0,0,0,.55)} .pa{width:104px;height:104px;border-radius:50%;background:#e0168f;margin:0 auto 12px;font-size:44px;line-height:108px} .phone b{display:block;font-size:31px;white-space:nowrap} .phone span{display:block;font-size:24px;color:#ff8fdc;margin:4px 0 14px;white-space:nowrap} .phone i{display:block;width:92px;height:44px;border-radius:24px;background:#e0162f;margin:0 auto}
.mtr{background:#15100c;padding:18px 24px 14px;border:7px solid #f2c21a;box-shadow:0 14px 34px rgba(0,0,0,.55);color:#f2c21a} .mtr span{font-size:21px} .mtr b{display:block;font-size:78px;line-height:1.05;color:#ff3b30;text-shadow:0 0 18px rgba(255,50,30,.7);font-variant-numeric:tabular-nums} .mtr em{font-size:25px}
.mornw{left:60px;top:560px;width:380px} .clk b{display:block;font-size:118px;line-height:1;color:#7a1732;letter-spacing:-.02em} .clk span{display:block;font-size:27px;white-space:nowrap} .clk em{display:inline-block;margin-top:20px;background:#7a1732;color:#fbf4e6;font-size:21px;padding:10px 16px;white-space:nowrap}
.prom{position:relative;background:#fffdf8;padding:20px 26px 18px;box-shadow:0 14px 34px rgba(40,10,20,.35);display:inline-block} .prom span{font-size:22px;color:#8a5a70} .prom b{display:block;font-size:42px;white-space:nowrap} .prom p{font-size:26px;color:#7a1732;white-space:nowrap} .prom s{position:absolute;left:14px;top:44px;text-decoration:none;font-size:62px;color:#e0162f;border:8px solid #e0162f;padding:0 14px;rotate:-10deg;background:rgba(255,253,248,.6)} .expw{left:66px;top:838px}
.road{background:#0d6b3c;color:#fff;border-radius:14px;border:6px solid #fff;padding:18px 20px 16px;box-shadow:0 14px 34px rgba(0,0,0,.5)} .road b{display:block;font-size:52px} .road span{font-size:28px;white-space:nowrap}
.ride{background:#fffdf8;border-radius:22px;padding:22px 24px;box-shadow:0 14px 34px rgba(0,0,0,.5)} .ride p{font-size:33px;padding-left:38px;position:relative} .ride p+p{margin-top:20px} .ride p span{display:block;font-size:20px;color:#8a5a70} .ride i{position:absolute;left:0;top:9px;width:20px;height:20px;border-radius:50%;background:#18a05a} .ride .o2{border-radius:3px;background:#e0168f}
.ly.st .in{white-space:normal;width:384px;line-height:1.16;font-size:86px}
.ly.off .in{color:#5a2338;text-shadow:none;font-weight:600;font-size:92px}
#mark{display:none}
'''
if V: css+='''
.ly.r1 .in,.ly.r2 .in{font-size:136px} #shade{background:linear-gradient(180deg,rgba(0,0,0,.2),rgba(0,0,0,0) 22%,rgba(12,2,10,0) 36%,rgba(12,2,10,.74) 46%,rgba(12,2,10,.7) 60%,rgba(12,2,10,.55) 100%)!important}
.player{left:80px;top:1318px;zoom:1} .player .bill{transform:scale(1.2);transform-origin:0 0} .player{width:486px;height:440px} .player .bill{width:404px}
.cd{left:80px!important;top:1120px!important} .platew{left:262px!important;top:1182px!important} .news{width:850px} .nt b{font-size:34px} .nt span{font-size:22px} .tent{padding:6px 22px 4px} .tent span{font-size:22px} .tent b{font-size:96px} .mail{padding:4px 24px 12px} .mb{margin-top:8px} .mail p{padding:3px 0 5px} .sign{width:180px;height:180px;border-width:18px} .sign b{font-size:36px} .sign span{font-size:29px}
'''
js='''
  (function(){
    var T0=%s,DUR=%s,LV=%s,BT=%s,$=function(i){return document.getElementById(i)},q=function(s){return [].slice.call(document.querySelectorAll(s))};
    var R=function(p){return Math.max(0,Math.min(1,p))}, inr=function(n){n=Math.round(n);var s=String(n);if(s.length<4)return s;var a=s.slice(-3),b=s.slice(0,-3);return b.replace(/\\B(?=(\\d\\d)+(?!\\d))/g,',')+','+a};
    q('.ov').forEach(function(o){ var s=+o.dataset.start,u=+o.dataset.duration,c=o.firstElementChild,k=o.className;
      if(k.indexOf('player')>=0) return;
      if(o.dataset.in==='1'){
        if(k.indexOf('crw')>=0){ tl.fromTo(c,{opacity:0},{opacity:1,duration:.05},s); tl.to(c,{opacity:.15,duration:.05},s+.09); tl.to(c,{opacity:1,duration:.05},s+.16); }
        else if(/tentw|platew|signw|expw|thrw/.test(k)) tl.fromTo(c,{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.16,ease:'power3.in'},s);
        else tl.fromTo(c,{opacity:0,y:34},{opacity:1,y:0,duration:.32,ease:'power3.out'},s); }
      if(o.dataset.out==='1') tl.to(c,{opacity:0,duration:.12},s+u-.14);
    });
    var li=q('#items li'),bc=q('#bc i'),cr=q('.crn'),NQ='ACTUALLY... BASICALLY... TECHNICALLY...';
    var ms=function(x){x=Math.max(0,Math.floor(x));return Math.floor(x/60)+':'+(x%%60<10?'0':'')+x%%60};
    var TK=[[0,10],[40.3,500],[49.2,5000],[52.9,20000],[56.5,900000],[67,1500000],[72.2,10],[80.9,10000000],[113.9,10],[128.8,45000],[146.3,10],[155,10000000],[162,10],[174.7,500],[180.2,10000000],[214,10]];
    kkOnUpdate(tl,function(t){ var T=t+T0,n=0,off=0;
      li.forEach(function(e){ var p=R((T-+e.dataset.t)/.25); n+=p; e.style.opacity=p>0?1:0; }); off=Math.max(0,n-3)*32; $('items').style.transform='translateY('+(-off).toFixed(1)+'px)'; $('tnow').textContent=ms(T);
      var v=10; for(var i=0;i<TK.length;i++){ if(T<TK[i][0]) break; var a=i?TK[i-1][1]:10,b=TK[i][1],p=R((T-TK[i][0])/1.1); v=b<a?(p>.1?b:a):a*Math.pow(b/a,p); } $('talk').textContent=inr(v);
      var x=T*10,k=Math.floor(x),l=(LV[Math.min(k,LV.length-1)]*(1-x+k)+LV[Math.min(k+1,LV.length-1)]*(x-k))/99; l=Math.pow(R(l),1.15);
      bc.forEach(function(e,i){ e.style.transform='scaleY('+(.16+.84*l*(.45+.55*Math.abs(Math.sin(T*3.1+(+e.dataset.k)*9+i*.7)))).toFixed(3)+')'; });
      var d=9; for(var j=0;j<BT.length&&BT[j]<=T;j++) d=T-BT[j]; cr.forEach(function(e){ e.style.scale=(1+.07*Math.exp(-d*9)).toFixed(3); });
      if($('nq')) $('nq').textContent=NQ.slice(0,Math.floor(R((T-49.2)/2.4)*NQ.length));
      if($('snd')){ $('snd').style.scale=T>54.35&&T<54.5?.88:1; $('snd').style.background=T>54.45?'#b9a5b0':'#e0168f'; $('snd').textContent=T>54.45?'SNOOZED':'SEND'; $('tom').style.opacity=T>54.6?1:0; }
      [['a',61.06],['b',135.2]].forEach(function(w){ var b=$('wnum'+w[0]); if(!b) return; var p=R((T-w[1]-4.3)/2.6); b.textContent=Math.round(480*p*p); $('mk'+w[0]).textContent=T>w[1]+5.88?'MIC TAKEN':'MIC FREE'; });
      if($('wetn')){ var w=R((T-117.6)/2.8); $('wetn').textContent=Math.round(82*w); $('wetb').style.transform='scaleX('+(.82*w).toFixed(3)+')'; }
      if($('phs')){ $('phs').textContent=T>125.27?'PHONE SEIZED':'CALLING...'; $('phs').style.color=T>125.27?'#7df0a2':'#ff8fdc'; $('phb').style.opacity=T>125.27?.25:1; }
      if($('mtr')){ var o=T>131.95; $('mtr').textContent=o?'OFF':(30+Math.floor((T-128.79)*4)*1.5).toFixed(2); $('mts').textContent=o?'FREE. ALSO CRYING.':'FARE'; }
      if($('lor')) $('lor').style.opacity=T>163?1:0;
    });
  })();
'''%(f(T0),f(DUR),json.dumps(LV,separators=(",",":")),json.dumps(BT,separators=(",",":")))
page=page.replace("</style>",css+"</style>",1)
SIDE=[(113.3,135.0),(185.1,188.7),(214.8,222)]; OFF=[(161.0,173.0)]
def lab(m):
    s=m.group(0); t=float(re.search(r'data-start="([\d.]+)"',s).group(1))+T0+.16; c=""
    if any(a<=t<b for a,b in SIDE): c="" if V else "st"
    elif any(a<=t<b for a,b in OFF): c="off"
    return s.replace('class="clip ly ',f'class="clip ly {c} ',1) if c else s
page=re.sub(r'<div id="ly\d+_\d+".*?</div></div>',lab,page,flags=re.S)
page=page.replace('<div id="endwrap"',"\n".join(body)+'\n<div id="endwrap"',1).replace("  kkBuild(tl);","  kkBuild(tl);"+js,1)
open(f"{d}/index.html","w",encoding="utf-8").write(page); print("overlays",len(body),d)
