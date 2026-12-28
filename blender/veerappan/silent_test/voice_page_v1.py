"""The page to WATCH the silent film with the user's own voice on it (28 Dec 2026). Like the page of V7, but no recording button, 1 more key (W = this line sounds wrong), its own marks, and 2 views: "film" = only the picture, big, no subs, no side notes, no player bar (a viewer reads ahead when subs are there), "work" = the whole V7 frame with subs and the player's own bar. S changes the view.
  python -I voice_page_v1.py <page of V7.html> <out.html> <mp4 name> <title> <memory key>
The V7 frame is 1280 x 720; the picture lies at x 120 to 1160, y 0 to 585 (16:9)."""
import sys
src, out, mp4, title, key = sys.argv[1:]; t = open(src, encoding="utf8").read()
def sub(a, b, n=1):
    global t; assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
sub("<title>Veerappan: silent film V7</title>", f"<title>{title}</title>"); sub('src="Veerappan_silent_test_v7.mp4"', f'src="{mp4}"'); sub("K='veerappan-silent-test-v7'", f"K='{key}'")
a, b = t.index('<div id="hint">'), t.index('<div id="count"'); t = t[:a] + '''<div id="hint"><b>Your voice is on the film now.</b> Click here or press Space to start.<br>Watch it like a stranger would: phone away, no stopping.<br><br>Press <b>M</b> the moment you get bored or want your phone.<br>Press <b>Q</b> if you didn't understand something.<br>Press <b>X</b> if you don't like a picture, or how the camera moves.<br>Press <b>W</b> if a line sounds wrong, or not like you.<br><br><b>F</b> is full screen. <b>S</b> shows the subs. The arrow keys jump 5 seconds.<br><span style="font-size:15px">It starts again where you stopped.</span></div></div>
''' + t[b:]
sub("#wrap{min-height:0;position:relative}", "#wrap{min-height:0;position:relative;overflow:hidden;background:#000}\n#hint{pointer-events:auto;cursor:pointer;z-index:3}\n#seek{flex:1 1 100%;accent-color:#ffa238;margin:0}\n#now{min-width:8.5em;font-variant-numeric:tabular-nums}")
sub("text-align:center;font-size:19px;pointer-events:none;", "text-align:center;font-size:19px;")
sub('<button class="main" id="r">Record: 3, 2, 1 (R)</button>', '<input id="seek" type="range" min="0" max="5102" step="1" value="0" aria-label="Where in the film"><button class="main" id="p">Play (Space)</button><span id="now"></span><button id="s">Show the subs (S)</button>')
sub('<button id="x">Picture no (X)</button>', '<button id="x">Picture no (X)</button><button id="w">Line sounds wrong (W)</button>')
a, b = t.index("let ct=0,rc=false;"), t.index("show();\n</script>"); t = t[:a] + '''const wr=document.getElementById('wrap'),sb=document.getElementById('s'),sk=document.getElementById('seek'),now=document.getElementById('now'),pb=document.getElementById('p');let film=true;
function view(){if(film){v.controls=false;const w=wr.clientWidth,h=wr.clientHeight,k=Math.min(w/1040,h/585);v.style.cssText='position:absolute;max-width:none;width:'+1280*k+'px;height:'+720*k+'px;left:'+((w-1040*k)/2-120*k)+'px;top:'+(h-585*k)/2+'px;clip-path:inset(0 '+120*k+'px '+135*k+'px '+120*k+'px)'}else{v.style.cssText='';v.controls=true}sb.textContent=film?'Show the subs (S)':'Only the film (S)'}
function flip(){film=!film;view()}
sb.onclick=()=>{flip();sb.blur()};addEventListener('resize',view);document.addEventListener('fullscreenchange',()=>{view();setTimeout(view,120)});v.addEventListener('loadedmetadata',()=>{sk.max=Math.floor(v.duration);view()});view();
const tick=()=>{now.textContent=f(v.currentTime)+' / '+f(v.duration||0);if(document.activeElement!==sk)sk.value=v.currentTime};v.addEventListener('timeupdate',tick);v.addEventListener('seeked',tick);
sk.oninput=()=>{v.currentTime=+sk.value};sk.onchange=()=>{sk.blur();save()};
const pp=()=>{v.paused?v.play():v.pause()};pb.onclick=()=>{pp();pb.blur()};v.addEventListener('play',()=>pb.textContent='Pause (Space)');v.addEventListener('pause',()=>pb.textContent='Play (Space)');
v.addEventListener('click',e=>{if(film){e.preventDefault();pp()}});document.getElementById('hint').onclick=()=>v.play();
document.getElementById('w').onclick=()=>add('line sounds wrong');
addEventListener('keydown',e=>{if(e.ctrlKey||e.altKey||e.metaKey)return;const k=e.key.toLowerCase();if(k==='arrowleft'||k==='arrowright'){e.preventDefault();v.currentTime=Math.max(0,v.currentTime+(k==='arrowleft'?-5:5));return}if(e.repeat)return;if(k==='s'){e.preventDefault();flip()}else if(k==='w'){e.preventDefault();add('line sounds wrong')}},true);
''' + t[b:]
open(out, "w", encoding="utf8", newline="\n").write(t); print("page", out)
