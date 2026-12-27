import re
F="S:/ACViO/Veerappan - The Man The Forest Hid/00 Film Bible/"
def rw(p, a, b):
    s=open(p,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; a=a.replace("\n",nl); b=b.replace("\n",nl); assert s.count(a)==1,(p,s.count(a),a[:60]); open(p,"w",encoding="utf8",newline="").write(s.replace(a,b))
rw(F+"Decision Log.md","| 08:50 | The thin mist steps","| 16:09 (PC) | **Go on with the next visuals of Chapters IV and V, no music today.** Claude's plan: only shots that stay in the film at any length; stills first, then the full renders after a yes. PC: the camp, the stream, Gopinatham in the morning, the farm by day. Mac: Meenyam road, boulders, Supreme Court, radio by day, hut at night, face-down photo, oil lamp | \"I am free today, so no FL today. So you go ahead and plan the next renders. Chop Chop, lets get it done. Lets finish next set of visuals as much as possible.\" |\n| 08:50 | The thin mist steps")
s=open(F+"Shot List.md",encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; k="Draft shot lists (Mac, 24 Dec;"; assert s.count(k)==1
new="""**Chapters IV and V, stills made 26 Dec (16:10 to 17:00), no full render before the user's yes.** Scripts in `motion/blender/veerappan`:

| Shot | Picture | Who, script |
|---|---|---|
| IV S05, S06 | Road to Meenyam; the boulders at the bend | Mac, `chapter4/build_ch04_s05-s06_meenyam-road_v1.py` |
| IV S10 | Supreme Court from the lawn | Mac, `chapter4/build_ch04_s10_supreme-court_v1.py` |
| IV S12 | The stream, a white cloth on a low branch | PC, `chapter4/build_ch04_s12_stream_v1.py` |
| V S01, S02, S08, S09, S10, S21 | The camp: night, the thrown blanket, the far lantern, the search, the rope (tied and open), by day empty | PC, `chapter5/build_ch05_camp_v1.py` (env `SHOT`) |
| V S12, S13, S14, S16 | Gopinatham in the morning: over the roofs, the tap, the small temple, the track between 2 hills. No statue (2022), no memorial | PC, `chapter5/build_ch05_gopinatham_v1.py` (env `SHOT`) |
| V S04 | The farm at 5 in the evening, dry, lamps off | PC, `chapter5/farm_day_v1.py` on `kidnap/farm/farm_v1.blend` |

S09 differs from its list: 3 dark men from behind carry the lanterns (the list said nobody). Lanterns alone looked like magic.

""".replace("\n",nl)
open(F+"Shot List.md","w",encoding="utf8",newline="").write(s.replace(k,new+k))
p="C:/Users/ACV/claude-memory/current-work.md"; s=open(p,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; m=re.search(r"_Last updated: ([^;_]*)",s); old=m.group(1).strip()
import datetime; now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
s=re.sub(r"_Last updated: [^_]*_",f"_Last updated: {now} (PC); prev {old}_",s,count=1); h='## In progress (PC): new ACVIO film "Veerappan" (2026-12-18)'; assert s.count(h)==1
s=s.replace(h,h+nl+f"- **{now[11:]} (PC, 26 Dec): next visuals, Chapters IV and V** (user, 16:09: \"plan the next renders... finish next set of visuals as much as possible\"; no music today, PC free). Stills first, full renders after a yes. PC: camp (6), stream, Gopinatham (4), farm by day. Mac: Meenyam road, boulders, Supreme Court (stills done 16:25), then radio, hut at night, face-down photo, oil lamp. List: film's `Shot List.md`.")
open(p,"w",encoding="utf8",newline="").write(s); print("ok",old)
