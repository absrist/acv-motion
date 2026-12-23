"""Innonde Haadu: story overlays on top of the built page. Usage (from hf-kk): python shared/over_innonde.py <page dir> [short]
Player with a repeat-one counter, cab-app cards, big lettering behind the couple, 3 min -> 3 hours clock, name card."""
import json, re, sys, os
d = sys.argv[1]; V = "short" in sys.argv[2:]
plan = json.load(open("innonde-haadu/plan.json", encoding="utf-8")); sh = plan["short"]
T0, T1 = (sh["start"], sh["end"]) if V else (0.0, plan["duration"])
wave = json.load(open("innonde-haadu/wave.json"))
HOOKS = [18.68, 58.03, 66.86, 78.97, 87.5, 120.57, 129.40, 131.94, 140.56, 149.82, 152.30, 157.38, 163.50]
f = lambda x: f"{x:.3f}".rstrip("0").rstrip(".")
page = open(f"{d}/index.html", encoding="utf-8").read()
stage, body, track = [], [], [40]

def clip(id_, a, b, inner, cls="", where=None):
    s, e = max(a, T0), min(b, T1)
    if e - s < 0.2: return
    track[0] += 1
    (body if where is None else where).append(f'<div id="{id_}" class="clip ov {cls}" data-start="{f(s-T0)}" data-duration="{f(e-s)}" data-track-index="{120+track[0]}" data-in="{1 if a >= T0 else 0}" data-out="{1 if b <= T1 and b < plan["duration"] else 0}">{inner}</div>')

CAR = '<svg viewBox="0 0 48 48" class="ic"><path d="M7 29v-6l4-1 4-8c.5-1 1.500-1.500 2.500-1.500h12c1 0 2 .5 2.600 1.300L37 21l4 1.500V29" fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/><path d="M18 31h12M13 22h22" stroke="currentColor" stroke-width="3" stroke-linecap="round"/><circle cx="14" cy="31" r="4" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="34" cy="31" r="4" fill="none" stroke="currentColor" stroke-width="3"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" class="ic"><path d="M6.600 10.800a15 15 0 0 0 6.600 6.600l2.200-2.200a1 1 0 0 1 1-.25 11.400 11.400 0 0 0 3.600.6 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1c0 1.250.2 2.450.57 3.570a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>'
REP = '<svg viewBox="0 0 24 24" class="ic"><path d="m17 2 4 4-4 4M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4 4-4M21 13v1a4 4 0 0 1-4 4H3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M11 10h1v4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
USER = '<svg viewBox="0 0 24 24" class="ic"><circle cx="12" cy="8" r="4" fill="currentColor"/><path d="M4 21c0-4.500 3.600-7 8-7s8 2.500 8 7z" fill="currentColor"/></svg>'

# ---- player: always on, repeat-one is tapped each time the hook is sung
bars = "".join(f'<i style="height:{max(8, round(h*100))}%"></i>' for h in wave)
clip("player", 0, plan["duration"], f'''<div class="glass pl"><img src="assets/img/cover.jpg" alt=""/><div class="pm"><div class="pt">ಇನ್ನೊಂದೇ ಹಾಡು</div><div class="ps">KANNADA KLUB</div>
<div class="wv"><div class="wb">{bars}</div><div class="wb wf" id="wfill">{bars}</div></div><div class="tm"><span id="tnow">0:00</span><span>2:54</span></div></div>
<div class="rp" id="rep"><div class="rr" id="ring"></div>{REP}<b id="cnt">×0</b></div></div>''', "player")
for i, h in enumerate([] if V else HOOKS):
    clip(f"plus{i}", h, h + 1.7, '<div class="chip">+1 <em>SONG</em></div>', "plus")

# ---- cab app
clip("cab1", 43.0, 57.4, f'''<div class="glass ucard"><div class="row"><div class="sq y">{CAR}</div><div class="gr"><div class="h">CAB ಬರ್ತಿದೆ</div><div class="s">Rooftop → ಮನೆ</div></div><div class="big"><span>3</span><small>min</small></div></div>
<div class="route"><u id="rfill"></u><b class="car" id="rcar">{CAR}</b></div></div>''', "low")
clip("cab2", 113.5, 119.9, f'''<div class="glass ucard"><div class="row"><div class="sq y">{CAR}</div><div class="gr"><div class="h">CAB ಬಂತು!</div><div class="s">Driver is waiting</div></div><div class="big wait"><span id="wait">0:00</span></div></div></div><div class="stem"></div>''', "low cpin")
clip("call", 134.1, 137.32, f'''<div class="glass ucard" id="callc"><div class="row"><div class="sq w">{USER}</div><div class="gr"><div class="h">DRIVER ಅಣ್ಣ</div><div class="s">calling…</div></div><div class="rb red">{PHONE}</div><div class="rb grn" id="grn">{PHONE}</div></div></div>''', "low")
clip("canc", 137.32, 140.45, f'''<div class="glass ucard cx"><div class="row"><div class="sq r">✕</div><div class="gr"><div class="h">RIDE CANCELLED</div><div class="s">Cancellation fee</div></div><div class="big" id="fee"><span>₹50</span></div></div></div>''', "low")

# ---- 3 minutes became 3 hours
clip("clock", 146.35, 152.9 if not V else 160, '<div class="ck"><span id="ckv">00:03:00</span><div class="cl"><i id="ckl1">3 MINUTES</i><i id="ckl2">3 HOURS</i></div></div>', "clock")
# ---- "what's your name?"
clip("name", 165.2, 174.3, f'''<div class="glass ucard"><div class="row"><div class="sq w">{USER}</div><div class="gr"><div class="s">NEW CONTACT</div><div class="fld"><span>Name</span><b id="cur"></b></div></div></div></div>''', "nm")

# ---- lettering behind the couple (needs the cut-out)
def rows():
    r = ""
    if V:  # the Short sees only a third of the picture: more, smaller rows
        for k in range(10):
            t, c = (("ONE MORE SONG", "en"), ("ಇನ್ನೊಂದೇ ಹಾಡು", "kn"))[k % 2]
            r += f'<div class="mr {c}" style="top:{8 + k * 108}px;font-size:{74 if c == "en" else 86}px;-webkit-text-stroke-width:{0 if c == "en" else 3}px" data-dir="{-1 if k % 2 else 1}"><span>{(t + " • ") * 8}</span></div>'
        return r
    for k, (t, c) in enumerate([("ONE MORE SONG", "en"), ("ಇನ್ನೊಂದೇ ಹಾಡು", "kn"), ("ONE MORE SONG", "en"), ("ಇನ್ನೊಂದೇ ಹಾಡು", "kn")]):
        r += f'<div class="mr {c} m{k}" data-dir="{-1 if k % 2 else 1}"><span>{(t + " • ") * 5}</span></div>'
    return r
for n, (a, b) in enumerate([(68.4, 78.85), (129.3, 133.4)]):
    clip(f"mq{n}", a, b, f'<div class="mq">{rows()}</div>', "mqw", stage)
    clip(f"cut{n}", a, b, '<img src="assets/img/inn_4_cut.png" alt=""/>', "cutw", stage)

css = """
.ov{position:absolute;z-index:70;font-family:"Outfit","Baloo Tamma 2",sans-serif;color:#fff6ef}
.ov .ic{width:100%;height:100%;display:block}
.glass{background:linear-gradient(135deg,rgba(58,14,40,.82),rgba(16,5,16,.86));border:1.5px solid rgba(255,220,230,.2);border-radius:30px;box-shadow:0 18px 50px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.14)}
.player{left:88px;top:52px;width:640px} .pl{display:flex;align-items:center;gap:22px;padding:18px 22px 18px 18px;height:148px}
.pl img{width:112px;height:112px;border-radius:20px;display:block} .pm{flex:1;min-width:0}
.pt{font-family:"Baloo Tamma 2";font-weight:700;font-size:31px;line-height:1.1;white-space:nowrap} .ps{font-size:16px;font-weight:600;letter-spacing:.28em;opacity:.8;margin-top:1px}
.wv{position:relative;height:30px;margin-top:5px} .wb{position:absolute;inset:0;display:flex;align-items:center;gap:2.500px} .wb i{flex:1;background:rgba(255,235,240,.28);border-radius:3px} .wf i{background:#ff3b52}
.tm{display:flex;justify-content:space-between;font-size:18px;font-weight:600;opacity:.85;margin-top:2px;font-variant-numeric:tabular-nums}
.rp{position:relative;width:76px;height:76px;border-radius:50%;background:#ff3b52;color:#fff;padding:19px;box-shadow:0 0 30px rgba(255,40,80,.55)} .rp b{position:absolute;right:-10px;top:-10px;min-width:40px;height:32px;padding:0 9px;border-radius:16px;background:#fff6ef;color:#8d0f26;font-size:19px;font-weight:800;line-height:32px;text-align:center}
.rr{position:absolute;inset:0;border-radius:50%;border:4px solid #ff6a7c;opacity:0}
.plus{left:748px;top:98px} .chip{background:#fff6ef;color:#b01030;font-weight:800;font-size:30px;padding:9px 22px;border-radius:30px;white-space:nowrap} .chip em{font-style:normal;font-weight:700;font-size:22px;letter-spacing:.06em}
.low{left:88px;top:748px;width:580px} .ucard{padding:22px 24px} .row{display:flex;align-items:center;gap:20px} .gr{flex:1;min-width:0}
.sq{width:76px;height:76px;border-radius:22px;padding:14px;flex:none} .sq.y{background:#ffc94d;color:#23060f} .sq.w{background:#fff6ef;color:#7c1230;padding:16px} .sq.r{background:#ff3b52;color:#fff;font-size:40px;font-weight:700;line-height:48px;text-align:center}
.h{font-family:"Outfit","Baloo Tamma 2";font-weight:700;font-size:31px;line-height:1.2;white-space:nowrap} .s{font-size:25px;font-weight:500;opacity:.85;white-space:nowrap}
.big{font-weight:800;font-size:62px;line-height:1;color:#ffc94d;display:flex;align-items:baseline;gap:6px;font-variant-numeric:tabular-nums} .big small{font-size:22px;font-weight:600} .wait{font-size:46px} .cx .big{color:#ff6a7c}
.route{position:relative;height:6px;border-radius:3px;background:rgba(255,255,255,.2);margin:30px 6px 14px} .route u{position:absolute;left:0;top:0;height:6px;width:100%;transform-origin:0 50%;background:#ffc94d;border-radius:3px} .car{position:absolute;left:0;top:-19px;width:44px;height:44px;border-radius:50%;background:#ffc94d;color:#23060f;padding:7px}
.cpin{top:690px} .stem{position:absolute;left:240px;top:122px;width:3px;height:52px;background:linear-gradient(#ffc94d,rgba(255,201,77,.2))}
.rb{width:66px;height:66px;border-radius:50%;padding:18px;color:#fff;flex:none} .red{background:#ff3b52} .red .ic{transform:rotate(135deg)} .grn{background:#2fbf6b}
.clock{left:96px;top:300px} .ck span{font-weight:800;font-size:118px;line-height:1;font-variant-numeric:tabular-nums;text-shadow:0 4px 30px rgba(20,0,20,.55)} .cl{position:relative;height:44px;margin-top:8px} .cl i{position:absolute;left:4px;top:0;font-style:normal;font-weight:700;font-size:30px;letter-spacing:.24em;color:#ffc94d;text-shadow:0 2px 14px rgba(20,0,20,.7);white-space:nowrap} #ckl2{color:#ff5468}
.nm{left:88px;top:330px;width:520px} .fld{display:flex;align-items:center;gap:12px;font-size:36px;font-weight:600;border-bottom:3px solid rgba(255,246,239,.55);padding-bottom:4px;margin-top:4px} .fld span{opacity:.45} .fld b{width:4px;height:38px;background:#ff3b52}
.mqw{inset:0;z-index:26;background:linear-gradient(180deg,rgba(30,0,22,.72),rgba(30,0,22,.6))} .cutw{inset:0;z-index:27} .cutw img{width:1920px;height:1080px;display:block}
.mq{position:absolute;inset:0;overflow:hidden} .mr{position:absolute;left:0;white-space:nowrap;line-height:1} .mr.en{font-family:"Archivo Black";font-size:236px;color:#ff2f4b} .mr.kn{font-family:"Baloo Tamma 2";font-weight:800;font-size:236px;color:#2b0620;-webkit-text-stroke:7px #ff9fb0;paint-order:stroke fill} .m0{top:28px}.m1{top:262px}.m2{top:556px}.m3{top:790px}
.ly .en{font-family:"Outfit";font-weight:800;font-size:.8em;letter-spacing:.01em}
#mark{display:none}
"""
css += "\n#plus3,#plus4{left:644px;top:46px}\n"   # beside the smaller player, clear of the big title
if V: css += """
#vtitle{display:none}
.player{left:70px;top:1525px;transform-origin:0 0} .pl{zoom:1.2} .player{width:768px}
.plus{left:300px;top:1410px} .low,.cpin{left:70px;top:915px;width:580px} .low .ucard{zoom:1.22} .low{width:708px} .stem{display:none}
.clock{left:70px;top:905px} .ck span{font-size:150px} #ckl2{color:#ffc94d}
"""
js = """
  (function(){
    var T0=%s, SD=%s, H=%s, $=function(i){return document.getElementById(i)};
    document.querySelectorAll('.ov').forEach(function(o){
      var s=+o.dataset.start, u=+o.dataset.duration, c=o.firstElementChild, plus=o.classList.contains('plus'), wide=o.classList.contains('mqw')||o.classList.contains('cutw');
      if(wide){ if(o.classList.contains('mqw')) tl.fromTo(o.firstElementChild,{opacity:0},{opacity:1,duration:.25},s); return; }
      if(plus){ tl.fromTo(c,{opacity:0,scale:.4,x:-30},{opacity:1,scale:1,x:0,duration:.35,ease:'back.out(2.2)'},s); tl.to(c,{opacity:0,y:-22,duration:.35,ease:'power2.in'},s+u-.4); return; }
      if(o.dataset.in==='1') tl.fromTo(c,{opacity:0,y:34,scale:.96},{opacity:1,y:0,scale:1,duration:.5,ease:'power3.out',transformOrigin:'0 50%%'},s+(o.id==='player'?.6:0));
      if(o.dataset.out==='1') tl.to(c,{opacity:0,y:-18,duration:.25,ease:'power2.in'},s+u-.27);
    });
    if(SD>100){ tl.set('#player',{scale:.84,transformOrigin:'0 0'},0);   // smaller while the painted title is on screen
      tl.to('#player',{scale:1,duration:.6,ease:'power2.inOut'},16.7); tl.to('#player',{scale:.84,duration:.35,ease:'power2.out'},78.6); tl.to('#player',{scale:1,duration:.6,ease:'power2.inOut'},92.5); }
    H.forEach(function(h){ var t=h-T0; if(t<0||t>SD-.3) return;
      tl.fromTo('#rep',{scale:1},{scale:.82,duration:.09,yoyo:true,repeat:1,ease:'power2.out',immediateRender:false},t);
      tl.fromTo('#ring',{scale:1,opacity:.95},{scale:2.1,opacity:0,duration:.8,ease:'power2.out',immediateRender:false},t+.08);
      tl.fromTo('#cnt',{scale:1.7},{scale:1,duration:.45,ease:'back.out(2.500)',immediateRender:false},t+.09); });
    if($('rfill')){ tl.fromTo('#rfill',{scaleX:0},{scaleX:.86,duration:13,ease:'none'},43.6-T0); tl.fromTo('#rcar',{x:0},{x:440,duration:13,ease:'none'},43.6-T0); }
    if($('callc')) for(var k=0;k<6;k++){ var b=134.5-T0+k*.42; tl.fromTo('#grn',{scale:1},{scale:1.16,duration:.1,yoyo:true,repeat:1,immediateRender:false},b); tl.fromTo('#callc',{rotation:-.9},{rotation:.9,duration:.07,yoyo:true,repeat:3,ease:'none',immediateRender:false},b); }
    if($('callc')) tl.set('#callc',{rotation:0},137.2-T0);
    if($('fee')) tl.fromTo('#fee',{scale:1},{scale:1.35,duration:.14,yoyo:true,repeat:3,ease:'power2.out',transformOrigin:'100%% 50%%',immediateRender:false},138.84-T0);
    if($('ckl2')){ tl.fromTo('#ckl1',{opacity:1,y:0},{opacity:0,y:-16,duration:.25,immediateRender:false},147.5-T0); tl.fromTo('#ckl2',{opacity:0,y:16},{opacity:1,y:0,duration:.3},147.7-T0); }
    document.querySelectorAll('.mr').forEach(function(m){ var o=m.closest('.ov'), s=+o.dataset.start, u=+o.dataset.duration, dir=+m.dataset.dir; tl.fromTo(m.firstElementChild,{x:dir>0?-60:-1500},{x:dir>0?-60-170*u:-1500+170*u,duration:u,ease:'none'},s); });
    document.querySelectorAll('.mr span').forEach(function(x){x.style.display='inline-block'});
    var pad=function(n){return (n<10?'0':'')+n}, ms=function(x){x=Math.max(0,Math.floor(x));return Math.floor(x/60)+':'+pad(x%%60)};
    kkOnUpdate(tl,function(t){ var T=t+T0, n=0; H.forEach(function(h){if(T>=h+.09)n++});
      $('tnow').textContent=ms(T); $('cnt').textContent='\\u00d7'+n; $('cnt').style.opacity=n?1:0; $('wfill').style.clipPath='inset(0 '+(100-100*T/174.3).toFixed(2)+'%% 0 0)';
      if($('wait')) $('wait').textContent=ms(T-113.5);
      if($('ckv')){ var p=Math.min(1,Math.max(0,(T-147.35)/1.5)); p=p*p*(3-2*p); var x=Math.round(180+10620*p); $('ckv').textContent=pad(Math.floor(x/3600))+':'+pad(Math.floor(x/60)%%60)+':'+pad(x%%60); }
      if($('cur')) $('cur').style.opacity=(Math.floor(T*2)%%2)?0:1; });
  })();
""" % (f(T0), f(T1 - T0), json.dumps(HOOKS))
font = '@font-face { font-family: "Baloo Tamma 2"; src: url("assets/fonts/BalooTamma2.ttf"); font-weight: 400 800; }\n'
page = page.replace("</style>", font + css + "</style>", 1)
page = re.sub(r'<span class="w">([A-Za-z][^<]*)</span>', r'<span class="w en">\1</span>', page)
page = page.replace('<div id="shade"', "\n".join(stage) + '\n<div id="shade"', 1)
page = page.replace('<div id="endwrap"', "\n".join(body) + '\n<div id="endwrap"', 1)
page = page.replace("  kkBuild(tl);", "  kkBuild(tl);" + js, 1)
open(f"{d}/index.html", "w", encoding="utf-8").write(page)
print("overlays:", len(body), "+", len(stage), d)
