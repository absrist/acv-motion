"""New words of the film after the user's answers of 2 Jan 2027, 16:15. number of the line in data.json -> new text, None = cut.
Rules: the simplest words; always clear who "he" is; never the word "account"; a detail from 1 source only gets a small number [1] on the screen."""
CUT = [150, 171, 172, 173, 174, 417, 418, 419, 420, 421, 460, 461, 549, 550, 551, 552, 817, 822, 823, 826, 827]
# ---- the small number on the screen instead of "by one account" (in the order of the film)
MARK = {
    41: "Half past 1. Maybe 3.",
    67: "Everybody had to move. His grandfather too.",
    75: "His family sold monkey meat. Tusks paid better.",
    83: "10 rupees for finding a tree. 25 for cutting it.",
    105: "13 times.",
    278: "28 August. At 4 in the afternoon, a judge in Mysuru gives them bail.",
    322: "31 August. A deal.",
    364: "Men go after Nagappa. If they catch him, they're to kill him.",
    379: "The gang gets smaller. From over 40 to 8 or 10.",
    381: "His time on the task force runs out in July 1991. His salary stops too.",
    687: "2 things come out.",
    706: "The operation had a name. Northern Star.",
    746: "Or a check-up, at a hospital in Salem.",
    794: "There's a truck, parked at the side.",
    800: "Then a minute of silence.",
}
# ---- by scene (the numbers of the page of 2 January)
SCENE = {
    1: {106: "What gets to him is a call from his own reporter, in Bengaluru.", 107: "People here are angry. They've heard a Tamil won't save a Kannadiga."},
    3: {128: "And he wants a statue uncovered.", 131: None},
    5: {169: "You want to see Rajkumar? That's 4 days on foot, Veerappan tells him.", 170: "It wasn't true. Rajkumar was 400 metres away."},
    8: {204: "There was a landmine under the road."},
    12: {242: "1998. The judge is still reading. It takes until the end of March."},
    13: {250: "But that was 2001. In August 2000, nobody knows this yet."},
    14: {279: "All that's missing is the bail money. The judge waits until half past 5. It doesn't come.", 280: "That was the prisoners' own business, the Chief Minister said later. But yes, something had gone wrong."},
    15: {284: "Kareem had 4 sons. All 4 wanted to join the police.", 285: "Only 1 got in. Shakeel.", 286: "August 1992. An informer comes to Shakeel. The gang's selling tusks, and the informer knows where."},
    18: {315: "Gopal's back in the forest. And this time, he gets 4 or 5 days with Rajkumar.", 316: "Rajkumar bathes in the stream. Then yoga, for nearly an hour. He's 71."},
    19: {318: "This time, Gopal has something with him.", 319: "A photo of Rajkumar's mother. He'd asked for it.", 320: "Rajkumar holds it to his face, and he cries."},
    20: {330: "No prisoners, no Rajkumar. That's Veerappan's rule.", 331: "And the court won't let the prisoners out."},
    22: {367: "Rajkumar tells Veerappan he won't run. He'd rather die here than run."},
    23: {376: "He pays for it himself. He even borrows from friends and family."},
    24: {384: "Veerappan's ready to give himself up, the brother tells him. But no police."},
    25: {395: "30 September. Gopal's back in Chennai. And he blames the escape.", 396: "Veerappan would've let them go, he said."},
    27: {403: "A politician in Tamil Nadu. And he doesn't hide that he feels for the Tamil Tigers, the rebels in Sri Lanka."},
    38: {447: "That's why he'd kidnapped Rajkumar, he said."},
    39: {448: "So why a Kannada star? Why not a Tamil one?", 449: "They'd talked about Rajinikanth, a task force chief wrote later."},
    40: {458: "It's Govindaraj, Rajkumar's son-in-law. He's a heart patient, and he'd collapsed 4 times in 10 days."},
    42: {464: "And Tamil Nadu put another fear in writing. If Rajkumar's harmed, Tamils in Karnataka could be attacked."},
    43: {467: "Rajkumar greets them in Tamil.", 470: "Her name is Bhanu. She's a doctor from Bengaluru, Rajkumar's told. And Nedumaran sent her."},
    44: {477: "That same day, an opposition leader wants Nedumaran arrested.", 478: "Then don't send me, Nedumaran answers. Send him."},
    45: {483: "11 November. Nedumaran gives in."},
    47: {488: "They've got nothing to give Veerappan. The Supreme Court won't let the prisoners out.", 489: "And still, they're quietly sure it'll work."},
    49: {499: "And they'd tied his hands twice. On the first night, and again when Nagappa ran."},
    51: {511: "16 November. A helicopter takes off from a school ground. And Rajkumar's on it."},
    52: {517: "Thaatha!"},
    53: {532: "And Veerappan's own answer? He'd won.", 533: "It's in a statement, from him and 2 militant leaders. They took Rajkumar so that both states would listen."},
    54: {535: "But Kolathur Mani, who was on that trip, said word had come days before."},
    58: {576: "2 years after Rajkumar came home, C. Dinakar writes a book. He'd been Karnataka's police chief that year."},
    59: {582: "And in November, Dinakar's book comes out. 20 crore, it claims."},
    61: {596: "Guilty of what? The reports don't agree. 1 says the kidnap. Another says sharing out the ransom.", 599: "We looked for the judgment, and we couldn't find it. So we don't know."},
    64: {611: "Tamil Nadu's Chief Minister? Only if it's necessary, he'd said."},
    70: {638: "4 of them ask for Kolathur Mani. The man from the trip that brought Rajkumar home."},
    71: {649: "4 December. Nagappa writes his last prayer.", 650: "4 days later, on 8 December, the 6th cassette comes.", 651: "The police fired at us, Veerappan claims on it. He swears he didn't kill Nagappa.", 652: "That same evening, they find Nagappa's body in the Changadi forest. It's the 106th day."},
    72: {657: "A few hundred metres away, there are 27 empty bullet shells."},
    73: {662: "In his diary, he'd got the next page ready. For 5 December.", 663: "It's empty."},
    78: {688: "Roughly where Veerappan is."},
    79: {703: "Why did he turn back? Vijay Kumar thought he'd smelt a trap.", 704: None, 705: None},
    81: {737: "He learns to speak like a Tamil from Sri Lanka. And he'll pretend he's a murderer."},
    82: {752: "Twice now, Veerappan hasn't come. Not to the guest house.", 753: "Not to the forest path."},
    85: {804: "There was a grenade too, the police chief said.", 805: "But the gang fired first.", 806: "The officer in the van tells it the other way round."},
    88: {829: "Veerappan's wife took it to court. He was caught 3 days earlier, she said. There was something in his buttermilk."},
    89: {835: "There was an official inquiry. 196 people spoke, his wife too. In the end, it believed the police."},
    90: {839: "We weren't there. So we leave it to you."},
    93: {856: "At the grave, somebody takes a handful of earth home with them."},
}
# ---- my own corrections (2 Jan, evening): every line with a quote card was compared with its source again. line: (new words, why)
FACT = {
    553: ("The police believed an armed Tamil group had planned it with Veerappan.", "2 Jan, 23:12: since lines 549 to 552 are cut, 'with him' pointed at Govindaraj"),
    601: ("And for the kidnapping itself? We haven't found 1 conviction we can be sure of.", "2 Jan, 23:12: the old line went against 596 ('1 says the kidnap')"),
    159: ("He's in good health, he tells them. And please, no violence.", "What he said on the tapes, as AP reported it. \"Home soon\" stood in no source."),
    160: ("He won't be home for another 3 months.", "Goes with the line before."),
    222: ("And the panel is careful. Some of it could be false, or exaggerated, it writes.", "The panel wrote both words: incorrect, and exaggerated."),
    345: ("He keeps thinking the same thing. If Veerappan catches me, he'll shoot me.", "He was afraid of Veerappan, not of \"they\"."),
    451: ("So was it for the Tamils? Veerappan told Gopal he was fighting for 6 crore people.", "He said 6 crore people, not 6 crore Tamils."),
    503: ("Veerappan had asked for 1 thing. Keep it quiet, for at least 3 days.", "The report has \"at least\"."),
    745: ("An operation on his eyes, that officer said.", "\"Nothing more\" wasn't his."),
    795: ("The driver told the men it was engine trouble, the police chief said.", "The chief only said what the driver told them. \"Pretended\" was ours."),
    834: ("The other said a claim like that needs evidence.", "He never asked a question. His exact words come on screen."),
    837: ("It was only hearsay, the judges said. Nothing backed it up.", "The ruling: \"only hear-say and not substantiated\"."),
}
# ---- my own pass through the whole film: where it wasn't clear who "he" is (the user, scene 15: "lets be clear about who's 'he'")
HE = {
    270: "So Kareem's gone to Delhi. To the Supreme Court.",
    304: "So Abdul Kareem went to Delhi.",
    337: "Veerappan's still holding all 4 of them.",
    390: "Srinivas was 37.",
    394: "Gopal gets to go home.",
    589: "The man who took it there only knew what he'd read in it.",
    721: "The officer who'd meet Veerappan that October said his left eye saw nothing. The right one was weak.",
    744: "Here the stories don't agree.",
    756: "We don't know what the officer said this time. We don't know how long Veerappan thought about it.",
    757: "We only know his answer.",
    772: "The officer's got 2 guns on him.",
    781: "But Veerappan doesn't turn his head.",
    782: "He doesn't look at the officer.",
    796: "Then the driver gets out.",
    819: "The police chief didn't deny it. They weren't sure Veerappan was dead, he said. And he didn't want to lose a single man.",
    832: "1 man lived, the book claims. That man knows, the reporter said. But he won't talk.",
}
ALL = {**{k: None for k in CUT}, **MARK, **HE, **{k: v[0] for k, v in FACT.items()}}
for s_ in SCENE.values(): ALL.update(s_)
if __name__ == "__main__":
    import json, sys
    L = {r["i"]: r["x"] for r in json.load(open(sys.argv[1], encoding="utf8"))["lin"]}; bad = 0
    from collections import Counter
    seen = Counter(k for d in (MARK, HE, FACT, {k: 0 for k in CUT}, *SCENE.values()) for k in d); print("twice:", [k for k, n in seen.items() if n > 1])
    for k in sorted(ALL):
        t = ALL[k]
        if k not in L: print("NO LINE", k); bad += 1; continue
        if t == L[k]: print("SAME", k, t); bad += 1
        if t and ("account" in t.lower() or " says" in t.lower().replace(" 1 says", "").replace("another says", "") or "—" in t): print("WORD", k, t); bad += 1
        if t and max(len(x.split()) for x in t.replace("?", ".").replace("!", ".").split(".") if x.strip()) > 17: print("LONG", k, t)
    old = sum(len(L[k].split()) for k in ALL if k in L); new = sum(len(ALL[k].split()) for k in ALL if ALL[k]); tot = sum(len(x.split()) for x in L.values())
    print("changed", sum(1 for k in ALL if ALL[k]), "cut", sum(1 for k in ALL if ALL[k] is None), "words before", tot, "after", tot - old + new, "left with 'account':", [k for k in L if "account" in L[k].lower() and k not in ALL], "problems", bad)
