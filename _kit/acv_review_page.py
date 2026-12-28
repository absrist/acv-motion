"""1 page for saying yes or no to many moving pictures (made for the user: 1 key says "not this one", 1 button writes the answer for the chat).
build(out_html, title, videos, pics)
  videos = [(button name, file name next to the page, [start second of every picture])]   1 or 2 of them, for example the short and the whole length
  pics   = [(group, number, title)]   in the same order as the starts
Keys: X not this one (again = fine), right / left next / previous picture, L short or whole length, F full screen, space start and stop. Marks and remarks stay when the page is closed."""
import json, html as H
def build(out, title, videos, pics, key=None):
    assert all(len(s) == len(pics) for _, _, s in videos), [len(s) for _, _, s in videos] + [len(pics)]
    t = PAGE.replace("@@TITLE@@", H.escape(title)).replace("@@KEY@@", json.dumps(key or title)).replace("@@V@@", json.dumps([[n, f, [round(x, 3) for x in s]] for n, f, s in videos], ensure_ascii=False)).replace("@@P@@", json.dumps([list(map(str, p)) for p in pics], ensure_ascii=False))
    open(out, "w", encoding="utf8", newline="\n").write(t)
PAGE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>@@TITLE@@</title>
<style>
html,body{margin:0;height:100%;background:#000;color:#d8d7d1;font:15px/1.45 "Segoe UI",sans-serif}
body{display:grid;grid-template-rows:minmax(0,1fr) auto auto}
#wrap{min-height:0;position:relative;background:#000}
#v{width:100%;height:100%;background:#000}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:9px 16px;background:#0b1110}
button{font:inherit;padding:7px 14px;border:1px solid #397f78;border-radius:4px;background:#12201e;color:#f2f0e9;cursor:pointer}
button.main{border-color:#ffa238;color:#ffd49a}
button:focus-visible,input:focus-visible{outline:2px solid #ffd49a;outline-offset:2px}
#now{min-width:16em;flex:1 1 220px}
#now b{color:#ffd49a;font-weight:600}
#chips{display:flex;gap:4px 14px;flex-wrap:wrap;padding:8px 16px;background:#071c1a;max-height:18vh;overflow:auto}
.g{display:flex;gap:3px;align-items:center;flex-wrap:wrap}
.g span{color:#858984;font-size:13px;margin-right:3px}
.g button{padding:1px 7px;font-size:13px;border-color:#303532;background:#111917;color:#a8aaa5}
.g button.on{border-color:#ffd49a;color:#ffd49a}
.g button.no{background:#701f1b;border-color:#701f1b;color:#f2f0e9;text-decoration:line-through}
#rows{display:none;flex-direction:column;gap:5px;padding:8px 16px;background:#0b1110;max-height:22vh;overflow:auto}
#rows label{display:flex;gap:10px;align-items:center}
#rows span{min-width:17em}
input{font:inherit;flex:1;padding:4px 8px;background:#071c1a;color:#e5e3dc;border:1px solid #303532;border-radius:4px}
#hint{position:absolute;left:0;right:0;top:27%;text-align:center;font-size:19px;pointer-events:none;text-shadow:0 0 12px #000}
#hint b{color:#ffd49a}
#toast{position:absolute;top:18px;left:50%;transform:translateX(-50%);padding:8px 18px;border-radius:4px;background:#12201eee;color:#ffd49a;opacity:0;transition:opacity .25s;pointer-events:none}
#toast.on{opacity:1}
@media (prefers-reduced-motion:reduce){#toast{transition:none}}
</style></head><body>
<div id="wrap"><video id="v" controls controlslist="nofullscreen" preload="metadata"></video><div id="toast" role="status"></div>
<div id="hint">Press <b>X</b> when you don't like a picture, or how the camera moves.<br>Everything you don't mark counts as yes.<br><br><b>&rarr;</b> next picture &nbsp; <b>&larr;</b> back &nbsp; <b>Space</b> starts and stops &nbsp; <b>F</b> full screen<br><br><span style="font-size:15px">Small and rough on purpose. Look at the camera, not at the sharpness.</span></div></div>
<div class="bar"><button class="main" id="x">Not this one (X)</button><button id="b" aria-label="Previous picture">&larr;</button><button id="n" aria-label="Next picture">&rarr;</button><button id="l"></button><button id="f">Full screen (F)</button><span id="now" role="status"></span><button class="main" id="c">Copy my answer</button></div>
<div><div id="rows"></div><div id="chips"></div></div>
<script>
const V=@@V@@,P=@@P@@,K='acv-review-'+@@KEY@@;
const $=i=>document.getElementById(i),v=$('v');let w=0,no={},pos=0,i0=-1;
try{const s=JSON.parse(localStorage.getItem(K)||'{}');no=s.no||{};w=s.w<V.length?s.w||0:0;pos=s.pos||0}catch(e){}
const id=i=>P[i][0]+' '+P[i][1],T=()=>V[w][2];
const cur=()=>{let i=0;const t=v.currentTime+.05;T().forEach((s,k)=>{if(s<=t)i=k});return i};
function save(){try{localStorage.setItem(K,JSON.stringify({no,w,pos:v.currentTime||pos}))}catch(e){}}
let tt;function toast(x){const e=$('toast');e.textContent=x;e.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('on'),1500)}
const C=[];{let g=null,box;P.forEach((p,i)=>{if(p[0]!==g){g=p[0];box=document.createElement('div');box.className='g';const s=document.createElement('span');s.textContent=g;box.append(s);$('chips').append(box)}const b=document.createElement('button');b.textContent=p[1];b.title=id(i)+', '+p[2];b.onclick=()=>go(i);box.append(b);C.push(b)})}
function go(i){i=Math.max(0,Math.min(P.length-1,i));$('hint').hidden=true;v.currentTime=T()[i]+.02;tick(i)}
function tick(i){i=i??cur();if(i===i0&&!tick.f)return;tick.f=0;C[i0]&&C[i0].classList.remove('on');i0=i;C[i].classList.add('on');C[i].scrollIntoView({block:'nearest'});$('now').innerHTML='';const b=document.createElement('b');b.textContent=id(i);$('now').append(b,' '+P[i][2]+'  ('+(i+1)+' of '+P.length+')')}
function rows(){const r=$('rows');r.innerHTML='';let n=0;P.forEach((p,i)=>{C[i].classList.toggle('no',id(i) in no);if(!(id(i) in no))return;n++;const l=document.createElement('label'),s=document.createElement('span'),t=document.createElement('input');s.textContent=id(i)+'  '+p[2];t.value=no[id(i)];t.placeholder="What's wrong? (if you like)";t.oninput=()=>{no[id(i)]=t.value;save()};l.append(s,t);r.append(l)});r.style.display=n?'flex':'none';save()}
function mark(){const i=cur(),k=id(i);if(k in no){delete no[k];toast(k+' is fine again')}else{no[k]='';toast('Not '+k+', '+P[i][2])}rows()}
let pend=-1,pp=false;
function src(k){const rd=v.readyState>0,i=v.src?(rd?cur():pend):-1,play=!!v.src&&(rd?!v.paused:pp);pend=i;pp=play;w=k;v.src=V[w][1];$('l').textContent=V.length>1?V[1-w][0]+' (L)':'';$('l').hidden=V.length<2;v.onloadedmetadata=()=>{if(i>=0)go(i);else if(pos>3&&pos<v.duration-3)v.currentTime=pos;if(play)v.play();tick.f=1;tick()}}
function full(){document.fullscreenElement?document.exitFullscreen():$('wrap').requestFullscreen()}
$('x').onclick=mark;$('n').onclick=()=>go(cur()+1);$('b').onclick=()=>go(v.currentTime-T()[cur()]>1.5?cur():cur()-1);$('l').onclick=()=>src(1-w);$('f').onclick=full;
$('c').onclick=()=>{const k=P.map((p,i)=>i).filter(i=>id(i) in no);const t=k.length?'Not these:\n'+k.map(i=>id(i)+'  '+P[i][2]+(no[id(i)]?': '+no[id(i)]:'')).join('\n')+'\nEverything else: yes, render it.':'I like all '+P.length+' pictures. Yes, render them all.';const ok=()=>toast('Copied. Paste it in the chat.');const old=()=>{const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove();ok()};navigator.clipboard?navigator.clipboard.writeText(t).then(ok,old):old()};
v.addEventListener('timeupdate',()=>tick());v.addEventListener('play',()=>$('hint').hidden=true);setInterval(()=>{if(!v.paused)save()},4000);
addEventListener('keydown',e=>{if(e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='INPUT')return;const k=e.key.toLowerCase();const a={x:mark,arrowright:$('n').onclick,arrowleft:$('b').onclick,f:full,l:()=>V.length>1&&src(1-w),' ':()=>v.paused?v.play():v.pause()}[k];if(a&&!(e.repeat&&k!=='arrowright'&&k!=='arrowleft')){e.preventDefault();a()}},true);
src(w);rows();
const TT=document.title;v.addEventListener('play',()=>document.title='PLAYING '+TT);for(const e of ['pause','ended'])v.addEventListener(e,()=>document.title=TT);/* the PC's renders pause while this title says PLAYING */
</script></body></html>'''
