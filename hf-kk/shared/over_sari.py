"""Sari Andlu overlays: swara pads lit by the chopped voice, two-track player, floors strip with falling swaras, merge box, nod counter, bass slider, 12 years / 12:00.
Usage (from hf-kk): python shared/over_sari.py <page dir> [short]"""
import json,re,sys
d=sys.argv[1]; V="short" in sys.argv[2:]
plan=json.load(open("sari-andlu/plan.json",encoding="utf-8")); sh=plan["short"]; DUR=plan["duration"]
T0,T1=(sh["start"],sh["end"]) if V else (0.0,DUR)
wave=json.load(open("sari-andlu/wave.json")); chops=[t for g in json.load(open("sari-andlu/chops.json")) for t in g]
f=lambda x:f"{x:.3f}".rstrip("0").rstrip(".")
page=open(f"{d}/index.html",encoding="utf-8").read(); body=[]; tr=[40]
def clip(i,a,b,inner,cls=""):
    s,e=max(a,T0),min(b,T1)
    if e-s<.2: return
    tr[0]+=1
    body.append(f'<div id="{i}" class="clip ov {cls}" data-start="{f(s-T0)}" data-duration="{f(e-s)}" data-track-index="{120+tr[0]}" data-in="{int(a>=T0)}" data-out="{int(b<=T1 and b<DUR)}">{inner}</div>')
# pads: sa / ri alternate on every chop, ga ma pa where she sings them
GMP=[22.1,67.1,76.0,111.2,129.9,156.95]; ev=[]; k=0
for t in chops:
    if any(g-.05<=t<=g+.75 for g in GMP): continue
    ev.append([round(t-T0,2),k%2]); k+=1
for g in GMP: ev+= [[round(g-T0,2),2],[round(g+.24-T0,2),3],[round(g+.48-T0,2),4]]
ev=sorted(e for e in ev if -.5<e[0]<T1-T0)
SW=["ಸ","ರಿ","ಗ","ಮ","ಪ"]
pads='<div class="pads">'+"".join(f'<div class="pad p{i}"><u></u><b>{x}</b></div>' for i,x in enumerate(SW))+'</div>'
for n,(a,b) in enumerate([(.3,24.4),(59.05,86.3),(104.0,113.0),(123.1,DUR)]): clip(f"pads{n}",a,b,pads,"padw")
# player: her track and his track
HER=[(0,24.6),(59,86.4),(104,122.9),(123,168.9)]; HIM=[(32.8,58.8),(86.9,103.8),(121.8,132)]
def bars(sp): return "".join(f'<i class="{"on" if any(a<=(j+.5)*DUR/64<b for a,b in sp) else ""}" style="height:{max(16,round(h*100))}%"></i>' for j,h in enumerate(wave))
clip("player",0,DUR,f'''<div class="cardx pl"><div class="pb"><s></s><s></s></div><div class="pn"><div class="pt">ಸರಿ ಅಂದ್ಲು</div><div class="ps">KANNADA KLUB</div></div>
<div class="tk"><div class="tr her"><em>ವಿದ್ಯಾ</em><div class="wb">{bars(HER)}</div></div><div class="tr him"><em>ನಾನು</em><div class="wb">{bars(HIM)}</div></div><div class="phd"><u id="phd"></u></div></div><div class="tm" id="tnow">0:00</div></div>''',"player")
eq=lambda c:f'<div class="eq {c}">'+"<i></i>"*9+'</div>'
if not V:
    clip("floors",26.0,49.9,f'<div class="cardx fl"><div class="fr"><b class="tag h">2F</b><span>ವಿದ್ಯಾ</span>{eq("eh")}</div><div class="fr"><b class="tag m">1F</b><span>ನಾನು</span>{eq("em")}</div></div>',"floors")
    for i,x in enumerate(SW[:4]): clip(f"sw{i}",42.45+i*.34,44.5+i*.34,f'<div class="swc">{x}</div>',"fall")
    for i,t in enumerate([53.72,54.2]): clip(f"bell{i}",t,t+1.0,'<div class="ring"></div>',"bell")
    clip("merge",55.6,59.05,'''<div class="cardx mg"><div class="h">Merge tracks?</div><div class="mb"><u class="a"></u><u class="b"></u></div><div class="bt"><span class="no">ಬೇಡ</span><span class="ok" id="ok">ಸರಿ</span></div></div>''',"merge")
clip("nodc",95.3,99.6,'<div class="cardx bs"><div class="row"><span class="h">Head nods</span><b class="v"><span id="nod">0</span></b></div><div class="dots">'+"<i></i>"*10+'</div></div>',"side")
clip("bass",99.8,103.95,'<div class="cardx bs"><div class="row"><span class="h">Bass</span><b class="v"><span id="bv">40</span>%</b></div><div class="sl"><u id="bf"></u><s id="bk"></s></div></div>',"side")
clip("yr",113.6,118.4,'<div class="cardx bs"><div class="row"><span class="h" id="yl">Practice</span><b class="v" id="yv">12 years</b></div></div>',"low")
css='''
@font-face{font-family:"Anek Kannada";src:url("assets/fonts/AnekKannada.ttf");font-weight:100 800;font-stretch:75% 125%}
.ov{position:absolute;z-index:70;font-family:"Google Sans",sans-serif;color:#12302f}
.cardx{background:rgba(255,250,241,.95);border-radius:26px;box-shadow:0 16px 40px rgba(4,20,20,.35)}
.padw{left:88px;top:914px} .pads{display:flex;gap:14px} .pad{position:relative;width:104px;height:104px;border-radius:24px;background:rgba(14,44,44,.78);border:2px solid rgba(255,250,240,.28);overflow:hidden;display:flex;align-items:center;justify-content:center} .pad u{position:absolute;inset:0;opacity:0} .pad b{position:relative;font-size:52px;font-weight:700;color:#fffaf0;line-height:1.2}
.p0 u{background:#ffc531}.p1 u{background:#ff7a4d}.p2 u{background:#1fc4ad}.p3 u{background:#ff9fb0}.p4 u{background:#8fd45f}
.player{left:1196px;top:930px;width:660px} .pl{display:flex;align-items:center;gap:18px;height:104px;padding:0 24px 0 18px}
.pb{width:66px;height:66px;border-radius:50%;background:#ffc531;display:flex;align-items:center;justify-content:center;gap:8px;flex:none} .pb s{width:8px;height:24px;border-radius:3px;background:#12302f}
.pt{font-weight:700;font-size:29px;line-height:1.25;white-space:nowrap} .ps{font-size:13px;font-weight:700;letter-spacing:.2em;opacity:.6;white-space:nowrap}
.tk{position:relative;flex:1;height:70px;display:flex;flex-direction:column;justify-content:space-between} .tr{display:flex;align-items:center;height:33px;gap:8px} .tr em{font-style:normal;font-weight:700;font-size:17px;width:46px;line-height:1.3} .wb{flex:1;height:30px;display:flex;align-items:center;gap:1.5px} .wb i{flex:1;border-radius:2px;background:rgba(18,48,47,.13)} .her .wb .on{background:#eda90c} .him .wb .on{background:#d2502a}
.phd{position:absolute;left:54px;right:0;top:-5px;bottom:-5px} .phd u{position:absolute;left:0;top:0;bottom:0;width:3px;border-radius:2px;background:#12302f}
.tm{font-weight:700;font-size:22px;width:50px;text-align:right;font-variant-numeric:tabular-nums}
.floors{left:1040px;top:497px} .fl{display:flex;gap:34px;padding:12px 26px 12px 14px;border-radius:22px} .fr{display:flex;align-items:center;gap:12px;font-weight:700;font-size:30px;line-height:1.3} .tag{font-size:22px;color:#fff;border-radius:12px;padding:8px 12px;line-height:1.2} .tag.h{background:#eda90c;color:#12302f} .tag.m{background:#d2502a}
.eq{display:flex;align-items:center;gap:4px;height:44px} .eq i{width:6px;height:44px;border-radius:3px;transform:scaleY(.12)} .eh i{background:#eda90c} .em i{background:#d2502a}
.fall{left:1300px;top:210px} .swc{width:76px;height:76px;border-radius:22px;background:#ffc531;font-weight:700;font-size:42px;line-height:74px;text-align:center;box-shadow:0 10px 24px rgba(0,0,0,.3)}
.bell{left:1356px;top:326px} .ring{width:120px;height:120px;border-radius:50%;border:6px solid #ffc531}
.merge{left:88px;top:560px;width:470px} .mg{padding:26px 28px} .h{font-weight:700;font-size:34px;line-height:1.25} .mb{margin:18px 0 22px} .mb u{display:block;height:18px;border-radius:9px;margin-bottom:10px} .mb .a{background:#eda90c;width:100%} .mb .b{background:#d2502a;width:72%} .bt{display:flex;gap:14px} .bt span{flex:1;text-align:center;font-weight:700;font-size:34px;line-height:1.3;padding:12px 0;border-radius:18px} .no{background:rgba(18,48,47,.1)} .ok{background:#0f7d72;color:#fff}
.side{left:88px;top:392px;width:430px} .bs{padding:20px 26px 24px} .row{display:flex;justify-content:space-between;align-items:center} .v{font-weight:700;font-size:44px;line-height:1.2;color:#d2502a;font-variant-numeric:tabular-nums;white-space:nowrap} .dots{display:flex;gap:9px;margin-top:14px} .dots i{flex:1;height:14px;border-radius:7px;background:rgba(18,48,47,.14)}
.sl{position:relative;height:16px;border-radius:8px;background:rgba(18,48,47,.14);margin:20px 0 6px} .sl u{position:absolute;left:0;top:0;bottom:0;width:100%;border-radius:8px;background:linear-gradient(90deg,#eda90c,#d2502a);transform-origin:0 50%} .sl s{position:absolute;left:-18px;top:-12px;width:40px;height:40px;border-radius:50%;background:#fff;border:6px solid #d2502a}
.low{left:88px;top:760px;width:430px} .low .bs{padding:18px 26px}
.ly .en{font-family:"Google Sans";font-weight:700}
#mark{display:none}
'''
if V: css+='''
.padw{left:70px;top:1338px} .pads{gap:20px} .pad{width:172px;height:150px;border-radius:34px} .pad b{font-size:76px}
.player{left:70px;top:1525px;width:784px;transform-origin:0 0} .player .pl{zoom:1.2}
.side,.low{left:215px;top:1330px;width:540px} .side .bs,.low .bs{zoom:1.2}
'''
js='''
  (function(){
    var T0=%s,DUR=%s,EV=%s,$=function(i){return document.getElementById(i)},q=function(s){return [].slice.call(document.querySelectorAll(s))};
    q('.ov').forEach(function(o){ var s=+o.dataset.start,u=+o.dataset.duration,c=o.firstElementChild;
      if(o.classList.contains('fall')){ tl.fromTo(c,{x:0,y:-20,opacity:0,rotation:-10},{y:60,opacity:1,duration:.3,ease:'power2.out'},s); tl.to(c,{x:-90,y:470,rotation:12,duration:1.35,ease:'power1.in'},s+.3); tl.to(c,{opacity:0,scale:.4,duration:.25},s+1.6); return; }
      if(o.classList.contains('bell')){ tl.fromTo(c,{scale:.35,opacity:1},{scale:1.9,opacity:0,duration:.9,ease:'power2.out'},s); return; }
      if(o.dataset.in==='1') tl.fromTo(c,{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:'power3.out'},s);
      if(o.dataset.out==='1') tl.to(c,{opacity:0,y:-14,duration:.2,ease:'power2.in'},s+u-.22);
    });
    if($('ok')) tl.fromTo('#ok',{scale:1},{scale:.86,duration:.09,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false},58.8-T0);
    if($('bk')){ tl.fromTo('#bf',{scaleX:.4},{scaleX:1,duration:1.5,ease:'back.out(1.6)'},101.7-T0); tl.fromTo('#bk',{x:150},{x:372,duration:1.5,ease:'back.out(1.6)'},101.7-T0); }
    var pads=q('.pads').map(function(p){return [].slice.call(p.querySelectorAll('.pad'))}), eh=q('.eh i'), em=q('.em i'), dots=q('.dots i');
    var ms=function(x){x=Math.max(0,Math.floor(x));return Math.floor(x/60)+':'+(x%%60<10?'0':'')+x%%60};
    kkOnUpdate(tl,function(t){ var T=t+T0,L=[0,0,0,0,0];
      for(var i=0;i<EV.length;i++){ var a=t-EV[i][0]; if(a<0) break; if(a<1) L[EV[i][1]]=Math.max(L[EV[i][1]],a<.03?a/.03:Math.exp(-(a-.03)/.17)); }
      pads.forEach(function(P){P.forEach(function(e,i){e.firstElementChild.style.opacity=L[i].toFixed(3);e.style.transform='translateY('+(4*L[i]).toFixed(1)+'px) scale('+(1-.05*L[i]).toFixed(3)+')';e.lastElementChild.style.color=L[i]>.45?'#12302f':'#fffaf0';})});
      $('tnow').textContent=ms(T); if(!%s) $('shade').style.opacity=(T<24.2||(T>132.3&&T<146.2))?.15:1; $('phd').style.left=(100*T/DUR).toFixed(2)+'%%';
      var her=(T<32.8||(T>41.3&&T<45))?1:.18, him=T>32.8?1:.18, b=Math.exp(-((T*107.67/60)%%1)*2.6);
      eh.forEach(function(e,i){e.style.transform='scaleY('+(.12+her*.8*Math.abs(Math.sin(T*(3.1+i*.37)+i*1.3))).toFixed(3)+')'});
      em.forEach(function(e,i){e.style.transform='scaleY('+(.12+him*.86*b*(.55+.45*Math.sin(i*2.1+1))).toFixed(3)+')'});
      if($('nod')){ var n=Math.max(0,Math.min(10,Math.floor((T-95.6)/.33)+1)); if(T<95.6)n=0; $('nod').textContent=n; dots.forEach(function(e,i){e.style.background=i<n?'#d2502a':'rgba(18,48,47,.14)'}); }
      if($('bv')){ var p=Math.max(0,Math.min(1,(T-101.7)/1.1)); p=1-Math.pow(1-p,3); $('bv').textContent=Math.round(40+70*p); }
      if($('yv')){ var z=T>=116.4; $('yl').textContent=z?'Tonight':'Practice'; $('yv').textContent=z?'12:00 AM':'12 years'; } });
  })();
'''%(f(T0),f(DUR),json.dumps(ev),int(V))
page=page.replace("</style>",css+"</style>",1)
page=re.sub(r'<span class="w">([A-Za-z&quot;]*[A-Za-z][^<]*)</span>',r'<span class="w en">\1</span>',page)
page=page.replace('<div id="endwrap"',"\n".join(body)+'\n<div id="endwrap"',1).replace("  kkBuild(tl);","  kkBuild(tl);"+js,1)
open(f"{d}/index.html","w",encoding="utf-8").write(page); print("overlays",len(body),"pad hits",len(ev),d)
