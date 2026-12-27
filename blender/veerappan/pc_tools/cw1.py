import re, sys, os
sys.stdout.reconfigure(encoding="utf8")
P = os.path.expanduser("~/claude-memory/current-work.md"); A = os.path.expanduser("~/claude-memory/Archive/current-work Veerappan 27 Dec 2026.md")
s = open(P, encoding="utf8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"
h = '## In progress (PC): new ACVIO film "Veerappan" (2026-12-18)'; a = s.index(h); b = s.index(nl + "## ", a + 5); sec = s[a:b]; L = sec.split(nl)
i0 = 1; iw = next(i for i, l in enumerate(L) if l.startswith("- **Waiting for the user:**")); io = next(i for i, l in enumerate(L) if l.startswith("- Older entries")); old = L[i0:iw]; rest = L[io:]
mac = [l for l in rest if "(Mac, 27 Dec)" in l]; assert len(mac) == 1
head = "# current-work, Veerappan: entries of 27 Dec 2026 until 15:12 (moved out of current-work.md, PC, 17:10)" + nl + nl
if not os.path.exists(A): open(A, "w", encoding="utf8", newline="").write(head + nl.join(x for x in old if x.strip()) + nl)
new = [h,
 "- **17:10 (PC, 27 Dec): THE USER SAID YES TO EVERYTHING.** 12:50 the 121 new pictures (VI to the Ending), 15:14 the ambulance film with people and people in all the other places, \"render everything\". Both machines take scenes from 1 list: `motion/blender/veerappan/render_queue_v1.py list` (114 scenes; `first` = before the others, `prefer` = first choice of a machine). PC loop: `pv/queue_pc.sh`, it stops by itself within 5 seconds when FL Studio, Premiere or Audacity opens and goes on 10 minutes after they close. Mac: `queue_mac.sh`. About 3 days with both, 4 to 5 if the PC renders only at night. State of every shot: the film's `00 Film Bible/Shot List.md`.",
 "- **The user's 2 changes to the ambulance (15:14) are built:** 4 men sit in the lit van before the doors shut (`CH12_S05_drive-off-with-men_v1`), and the truck stands along the road, its back to the van, in the cold open (INTRO_S07 v2) and at the shooting (`CH12_S06_police-wait_v2`, flash layers v2). Small film with both: `10 Exports/Review Drafts/CH12_ambulance_with-people_preview_v2.mp4` (being put together). Script XII needs 1 corrected line about the truck: part H of the 1:20 plan.",
 "- **The 7 other places move now** (`figures/move_people_v1.py`: VI S06, S39, VII S01, IX S01, S03, X S18; XI S06 is a 4K still): small previews are being made, then the full renders.",
 "- **Power cut 15:21 to 15:59 (PC, 27 Dec),** the 3rd in 2 days: 5 half-written pictures, made again, nothing else lost; the Mac went on on battery. The user will buy a UPS. After a cut: steps in `Tools/Blender.md`.",
 "- **All 13 new camera moves of 26 Dec are finished** (lantern v4 and two stacks v2 by the Mac were the last), 23 stills in 4K too.",
 "- **Waiting for the user:**",
 "  1. The silent test v4 in one go (`Veerappan_silent_test_v4 - WATCH HERE.html`; M = bored, Q = didn't understand, X = picture no), then yes or changes to the 1:20 plan (`02 Script/Drafts/Veerappan_1h20_plan_v1.md`). The shorter scripts wait for it.",
 "  2. Chapter III's draft with sounds (`CH03_timing_draft_v2_with-sounds_v1.mp4`). 3. The YouTube title (our pick: \"Why Couldn't 2 States Catch Veerappan?\"). 4. 4 or 5 lines about August 2026 at the end, yes or no. 5. The 2 Nagappas (our pick: \"Maradagi\" / \"H. Nagappa\").",
 "  6. Record Chapter II any day (guide v2 is ready). A phone recording of a ceiling fan, 20 s, would help. Scripts to read when they like: I v2, \"Let's assume\" v4, IX v2, X v3, XI v3, XII v4, Ending v2.",
 "- Older entries: `Archive/current-work Veerappan 18-26 Dec 2026.md` and `Archive/current-work Veerappan 27 Dec 2026.md`.", mac[0]]
tail = [l for l in rest if l not in mac and not l.startswith("- Older entries") and l.strip()]
print("kept from the end:", [t[:80] for t in tail]); s = s[:a] + nl.join(new + tail) + nl + s[b:]
m = re.search(r"_Last updated: ([^;_]*)", s); s = s[:m.start()] + "_Last updated: 2026-12-27 17:10, PC; prev " + m.group(1).strip() + "_" + s[s.index("_", m.end()) + 1:]; open(P, "w", encoding="utf8", newline="").write(s); print(s[:s.index("## ")]); print(len(old), "old lines moved to the archive")
