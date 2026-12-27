import re, time
P="S:/ACViO/Veerappan - The Man The Forest Hid/"; H="C:/Users/ACV/claude-memory/"
def rd(p): b=open(p,"rb").read(); return b.decode("utf8").replace("\r\n","\n"), b"\r\n" in b
def wr(p,t,crlf): open(p,"wb").write((t.replace("\n","\r\n") if crlf else t).encode("utf8"))
p=P+"03 Storyboard/Chapter XII - The Ambulance - shot list v1.md"; t,c=rd(p); assert "## With people" not in t
t=t.rstrip("\n")+"""

## With people: preview v1 (PC, 27 Dec, WAITS for the user's yes)

The user, 27 Dec 12:50: "we can show some cops, shooting at the ambulance, without showing their faces". 13:09: the flashes in Veerappan's red. **After their yes this table replaces "People: none", the S05, S06 and S08 lines and "Red: nothing" above. Until then nothing of it is rendered in full.**
Film: `10 Exports/Review Drafts/CH12_ambulance_with-people_preview_v1.mp4` (3:12, 0:27 to 3:40 of the chapter, every sentence typed under its picture). Stills: `03 Storyboard/Review sheets/People in VI to XII`.

| From | Shot | What we see | Scene (`chapter12/`) |
|---|---|---|---|
| 0:27 | S03 | The van waits, empty | Mac, village edge v2 |
| 0:34 | S04 | 2 dark men in the front seats, from behind; the camera slides from the driver to the officer | `build_ch12_s04_two-in-front_v1.py` SHOT=CAB, 528 frames |
| 0:57 | S03B | 2 dark men walk to the lit van | `build_ch12_s03b_two-men_v1.py` SHOT=IN, 168 |
| 1:01 | S03B | Only their shadows on the curtains, then they walk off | same, SHOT=LOOK, 216 |
| 1:09 | S05 | Veerappan in dark red from behind, 3 dark men follow | `build_ch12_s05_he-comes_v2.py`, 216 |
| 1:17 | S05 | The officer sits still; the red shape is only in the small mirror | two-in-front, SHOT=BEHIND, then MIRROR, 288 |
| 1:29 | S05 | Doors close, it drives off | Mac, drive-off v3 |
| 1:36 | S06 | The cold open's road | there |
| 1:44 | S06 | The camera falls back, the policemen's backs come in; the van comes and stops, rifles go up, the driver walks off | `build_ch12_s06_police-wait_v1.py`, 888 |
| 2:19 | S07 | The van far off, nobody | Mac, van-far v2 |
| 2:37 | S08 | Headlights out on "fired", black, the clock runs; from "And the police fired back" red flashes show the policemen, about 9 s; then black and the 2 typed lines | `flash_police_layers_v1.py` + `flash_police_mix_v1.py` (TIMES from the real voice) |
| 3:20 | S07 | The van far off, lights out, nobody | Mac, van-far v2, last frame |

**Fairness:** only the police are seen firing, because both accounts agree on that. Who fired first stays in the voice and in the 2 lines. Nobody is seen being hit: no blood, no holes, no bodies, no badge, no face. The flashes never fill more than a quarter of the picture faster than 3 times a second (measured: 15.5%).
"""
wr(p,t,c); print("shot list ok")
p=H+"current-work.md"; t,c=rd(p); now=time.strftime("%Y-%m-%d %H:%M"); m=re.search(r"_Last updated: ([^;_]*)",t); old=m.group(1); t=t.replace("_Last updated: "+old,f"_Last updated: {now}, PC; prev "+old,1)
t=re.sub(r"(_Last updated: [^;_]*; prev [^;_]*); prev [^_]*_",r"\1_",t,count=1)
a="- **12:50 (PC, 27 Dec): THE USER SAID YES to the 121 new pictures**"; assert t.count(a)==1
t=t.replace(a,f"- **{now[-5:]} (PC, 27 Dec): Chapter XII with people is a small moving film, 3:12,** waits for the user's look and their yes: `10 Exports/Review Drafts/CH12_ambulance_with-people_preview_v1.mp4`, 7 stills in `03 Storyboard/Review sheets/People in VI to XII`, plan at the end of the chapter's shot list. The 2 men in the front seats are a 13th place. No full render of a scene with people before that yes. CH12_S03 and S07 are free again, 12 scenes stay held.\n"+a)
def one(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o[:70]); t=t.replace(o,n)
one("desk is done (12:44, checked), farm by day is running since 12:44.","desk (12:44) and farm by day (14:36) are done and checked; since 14:36 the 4K stills, then the big list.")
one("1. The people plan for Chapters VI to XII (12 places, 3 stills shown).","1. The people plan for Chapters VI to XII (13 places; watch `CH12_ambulance_with-people_preview_v1.mp4`, 3:12).")
one("3. Chapter XII's gun flash test (`CH12_S08_gun-flashes_test_v1_720p.mp4`).","3. (Chapter XII's gun flashes are now part of 1.)")
wr(p,t,c); print("current-work ok"); print([l[:200] for l in t.split("\n") if l.startswith("_Last updated")])
