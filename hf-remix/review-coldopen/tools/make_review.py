# Builds review-coldopen/index.html: the cold-open base video with the script lines on screen (script v5).
import json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S1 = [(0.2,2.5,'<i>[ the drop of Ranjha x Waalian ]</i>'),(2.6,3.9,'Twenty-seven million.'),(4.6,7.2,"That's how many times people have played one of my remixes."),(7.2,9.0,'Ranjha, from Shershaah, mixed with Waalian.')]
S2 = [(9.3,10.3,"I'm ACV."),(10.3,13.6,'For years, this channel has been nothing but remixes and mashups.'),(13.6,16.6,'Bollywood songs, taken apart, and put back together.'),(17.8,20.2,"So I've had a front-row seat"),(20.2,23.6,"to what's been happening to Bollywood music.")]
S3 = [(0.6,2.2,"Remixing isn't wrong."),(2.4,5.0,'Music has always borrowed from music.'),(6.0,7.6,'But something has changed.'),(7.6,9.6,"Something you've probably noticed too."),(9.8,13.4,'Open any big Bollywood album today, and listen closely.'),(13.4,16.4,'<i>[ long beat ]</i>'),(16.6,18.6,"The biggest songs aren't new."),(19.2,22.8,"They're old songs, wearing new clothes.")]
S4 = [(0.4,5.6,'In December 2025, a film called Dhurandhar did something no Hindi film had done before.'),(5.8,11.4,"Every song on its album sat on Spotify's Global Top 200, at the same time."),(11.8,15.4,'And some of those songs were built on music from decades ago.'),(15.6,18.8,'One of them comes from a film released in 1960.'),(20.0,21.8,"So here's the question."),(23.0,24.9,'Why is every Bollywood hit now a remix?'),(24.9,26.6,"And who's paying for it?"),(27.8,30.4,'To answer it, we have to go back to 1994,'),(30.4,33.6,'and follow the story all the way to today.')]
caps = S1 + S2 + [(a+25,b+25,t) for a,b,t in S3] + [(a+48,b+48,t) for a,b,t in S4]
labels = [(0,9,'S01 · THE 27 MILLION COUNTER'),(9,25,'S02 · KEYS PRESSING · NOT BUILT YET'),(25,48,'S03 · OLD SONGS IN NEW CLOTHES'),(48,82,'S04 · DHURANDHAR ON THE CHARTS'),(82,93,'LIGHT INTRO · V3 R3 · CHIMES'),(93,99,'S05 · TITLE CARD')]
html = '''<!doctype html><html lang="en" data-resolution="landscape"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1920, initial-scale=1.0"/>
<title>Remix cold open - review with script v5</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
@font-face{font-family:"Poppins";src:url("assets/fonts/Poppins-Medium.ttf") format("truetype");font-weight:500}
@font-face{font-family:"Poppins";src:url("assets/fonts/Poppins-SemiBold.ttf") format("truetype");font-weight:600}
html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#000}
#root{position:relative;width:1920px;height:1080px;font-family:"Poppins",sans-serif}
#base{position:absolute;left:0;top:0;width:1920px;height:1080px}
.cap{position:absolute;left:0;right:0;bottom:44px;text-align:center;opacity:0}
.cap span{display:inline-block;max-width:1500px;padding:12px 26px;border-radius:12px;background:rgba(0,0,0,.78);color:#fff;font-size:36px;font-weight:500;line-height:1.3}
.lab{position:absolute;left:0;right:0;top:20px;text-align:center;opacity:0}
.lab span{display:inline-block;padding:6px 16px;border-radius:8px;background:#ffd900;color:#0b0b0c;font-size:19px;font-weight:600;letter-spacing:.12em}
#ph{position:absolute;left:0;right:0;top:430px;text-align:center;color:#8d8a83;font-size:38px;line-height:1.5;opacity:0}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="99" data-width="1920" data-height="1080">
<video id="base" class="clip" src="assets/media/base.mp4" muted playsinline data-start="0" data-duration="99" data-track-index="1"></video>
<audio id="snd" class="clip" src="assets/media/base.wav" data-start="0" data-duration="99" data-track-index="2" data-volume="1"></audio>
<div id="ph" class="clip" data-start="0" data-duration="99" data-track-index="3">S02: keys pressing across the keyboard, one remix after another<br>(no channel page, dates or numbers; still to build)</div>
<div id="caps" class="clip" data-start="0" data-duration="99" data-track-index="4">CAPS</div>
<div id="labs" class="clip" data-start="0" data-duration="99" data-track-index="5">LABS</div>
</div>
<script>
const CAPS=JSON_CAPS, LABS=JSON_LABS;
const cl=(v)=>Math.max(0,Math.min(1,v));
const c=document.querySelectorAll(".cap"), l=document.querySelectorAll(".lab");
function at(t){
 CAPS.forEach((x,i)=>c[i].style.opacity=cl(Math.min((t-x[0])/0.15,(x[1]-t)/0.15)));
 LABS.forEach((x,i)=>l[i].style.opacity=(t>=x[0]&&t<x[1])?1:0);
 document.getElementById("ph").style.opacity=cl(Math.min((t-9.2)/0.4,(25-t)/0.4));
}
window.__timelines=window.__timelines||{};
const tl=gsap.timeline({paused:true});tl.to({},{duration:99});
window.addEventListener("hf-seek",(e)=>at(e.detail.time));
document.fonts.ready.then(()=>{at(0);window.__timelines["main"]=tl;});
</script></body></html>'''
html = html.replace('CAPS', ''.join(f'<div class="cap"><span>{t}</span></div>' for a,b,t in caps), 1)
html = html.replace('LABS', ''.join(f'<div class="lab"><span>{t}</span></div>' for a,b,t in labels), 1)
html = html.replace('JSON_CAPS', json.dumps([[a,b] for a,b,t in caps])).replace('JSON_LABS', json.dumps([[a,b] for a,b,t in labels]))
open(os.path.join(P, 'index.html'), 'w').write(html)
print(len(caps), 'captions')
