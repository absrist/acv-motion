"""The short recording page with only the lines that have no voice yet, and the whole script of version 9 in one file (PC, 2 Jan 2027).
  PY -I checks/new_lines_page.py <page.html> <script.md>     run from inside silent_test, after film_v9.py plan"""
import os, sys, json, html, re
A = sys.argv[1:]; sys.path.insert(0, os.getcwd()); sys.argv = ["x", "none"]
import film_v9 as F
E = html.escape; B = F.B; R = []; tm = lambda t: f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"
for k in B.ORDER:
    for e, a in zip(F.table(k), F.V9.news(k)):
        if e[4] is not None and e[5] > 0: R.append((k, e[4], B.start(k) + a, e[2], e[4] in F.NEW and e[4] not in F.VOICE))
N = [i for i, r in enumerate(R) if r[4]]; words = sum(len(R[i][3].split()) for i in N); mins = words / 2.6 / 60 + len(N) * 1.5 / 60
nm = lambda k: " ".join(x for x in B.NAME[k] if x) or k
H, last, n, g = [], None, 0, []
for q, i in enumerate(N):
    k, no, t, x, _ = R[i]
    if k != last: H.append(f"<h2>{E(nm(k).title() if k in ('Open', 'End') else nm(k))}</h2>"); last = k
    run = i - 1 in N and R[i - 1][0] == k      # the line before is new too: no need to repeat it
    bf = "" if run or i == 0 or R[i - 1][0] != k else f'<p class="c">{E(R[i - 1][3])}</p>'; af = "" if i + 1 in N or i + 1 >= len(R) or R[i + 1][0] != k else f'<p class="c">{E(R[i + 1][3])}</p>'
    H.append(f'<div class="l" tabindex="0" role="checkbox" aria-checked="false" data-n="{no}"><span class="n">{q + 1}</span><div>{bf}<p class="x">{E(x)}</p>{af}</div><span class="t">{tm(t)}</span></div>')
css = """:root{--bg:#0a1211;--card:#111c1a;--line:#24403c;--text:#e3e1da;--soft:#a5aba5;--gold:#ffc27a;--teal:#6fc9bb}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:18px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:920px;margin:0 auto;padding:40px 20px 120px}h1{font-size:30px;line-height:1.2;margin:0 0 10px}h2{font-size:17px;color:var(--teal);margin:44px 0 10px;letter-spacing:.02em}ul{margin:14px 0 0;padding-left:22px;color:var(--soft);font-size:16px}li{margin:5px 0}li b{color:var(--text);font-weight:600}
.l{display:grid;grid-template-columns:44px 1fr 66px;gap:12px;padding:15px 16px;border:1px solid var(--line);border-radius:6px;background:var(--card);margin:10px 0;cursor:pointer;outline-offset:3px}.l:focus-visible{outline:2px solid var(--teal)}.n{color:var(--soft);font-size:15px;padding-top:7px;font-variant-numeric:tabular-nums}.t{color:var(--soft);font-size:14px;text-align:right;padding-top:8px;font-variant-numeric:tabular-nums}.x{margin:0;color:var(--gold);font-size:25px;line-height:1.38}.c{margin:0 0 4px;color:var(--soft);font-size:16px}.x+.c{margin:6px 0 0}.l[aria-checked=true]{opacity:.42}.l[aria-checked=true] .n::before{content:"\\2713 ";color:var(--teal)}
#bar{position:fixed;left:0;right:0;bottom:0;background:#0d1715;border-top:1px solid var(--line);padding:12px 20px;display:flex;gap:16px;justify-content:center;align-items:center;font-size:16px}#bar button{font:inherit;color:var(--text);background:none;border:1px solid var(--line);border-radius:5px;padding:6px 14px;cursor:pointer}@media(max-width:600px){.l{grid-template-columns:30px 1fr;padding:13px}.t{grid-column:2;text-align:left;padding:0}.x{font-size:22px}}@media print{body{background:#fff;color:#000}.l{break-inside:avoid;background:#fff}.x{color:#000}#bar{display:none}}"""
js = """const K='veer-v9-new-lines-1',L=[...document.querySelectorAll('.l')],S=new Set(JSON.parse(localStorage.getItem(K)||'[]')),B=document.getElementById('b');function d(){L.forEach(e=>e.setAttribute('aria-checked',S.has(e.dataset.n)));B.textContent=S.size?S.size+' of '+L.length+' read':'Click a line when it is read'}function t(e){const n=e.dataset.n;S.has(n)?S.delete(n):S.add(n);localStorage.setItem(K,JSON.stringify([...S]));d()}L.forEach(e=>{e.onclick=()=>t(e);e.onkeydown=v=>{if(v.key===' '||v.key==='Enter'){v.preventDefault();t(e)}}});document.getElementById('r').onclick=()=>{S.clear();localStorage.removeItem(K);d()};d()"""
open(A[0], "w", encoding="utf8", newline="\n").write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Veerappan: the {len(N)} new lines to read</title><style>{css}</style></head><body><main>
<h1>{len(N)} new lines to read, about {round(mins)} minutes</h1>
<ul><li>Read only the <b>gold lines</b>, from top to bottom, in 1 recording. The grey ones are there so you know what comes before and after.</li><li>Leave about <b>1 second</b> between 2 lines. I'll cut them apart.</li><li>A mistake? Wait 2 seconds, then read the whole line again.</li><li>Audacity as before: mono, 48000 Hz, no effects. Your loudest words between -12 and -6 dB, and 10 seconds of silence at the start. The take of 28 December was too quiet.</li><li>The time on the right is where the line comes in version 9.</li></ul>
{''.join(H)}
</main><div id="bar"><span id="b"></span><button id="r" type="button">Start again</button></div><script>{js}</script></body></html>""")
o = ["# Veerappan: The Man The Forest Hid. The whole script of version 9", "", f"2 January 2027. {len(R)} lines, {sum(len(r[3].split()) for r in R)} words, {tm(F.B.start('End') + F.V9.timed9('End')[-1][1])} long. This is the newest text of every chapter; the older chapter scripts stay as history.", "", "- **Bold** = new or changed since version 8, no voice yet.", "- [1], [2] … = the small number that stands on screen at this line. It leads to the source list below the video.", "- (words cut from the old reading) = shortened, your old voice still fits.", ""]
mk = {i: n + 1 for n, i in enumerate(F.W9["mark"])}; last = None
for k, no, t, x, new in R:
    if k != last: o += ["", f"## {nm(k).title() if k in ('Open', 'End') else nm(k)}", ""]; last = k
    o.append(f"- {tm(t)} " + (f"**{x}**" if new else x) + (f" [{mk[no]}]" if no in mk else "") + (" (words cut from the old reading)" if no in F.VOICE else ""))
open(A[1], "w", encoding="utf8", newline="\n").write("\n".join(o) + "\n"); print(len(N), "new lines,", words, "words, about", round(mins, 1), "minutes |", len(R), "lines in all")
