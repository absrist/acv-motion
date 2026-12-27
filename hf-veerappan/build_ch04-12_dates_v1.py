"""Veerappan Chapters IV to XII and the Ending: the date and day layers (PC, 27 Dec 2026), in the film's own gold date letters. See-through, 24 fps, 1 file for each date; they stand still,
the editor cuts or fades them. Top left the date, top right the day of the kidnap or the clock (as "ABOUT 9 PM" in the opening).
  python build_ch04-12_dates_v1.py            writes dates-04-12/<name>/index.html (needs numpy: the ComfyUI python)
  bash render_dates_pc.sh [lanes]             renders what's missing and copies it to 05 Videos/Graphics/<chapter>/Overlays/"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MO = os.path.dirname(HERE); sys.path.insert(0, os.path.join(MO, "_kit"))
import acv_cards, acv_routes as R
OUT = os.path.join(HERE, "dates-04-12"); D = "\n.days { display: none !important; }\n"; N = "\n.neon, .dateback { display: none !important; }\n"
L = [("CH04_S00_day-30", 10, None, "DAY 30 / 108"), ("CH04_S04_14-august-1992", 11, "14 AUGUST 1992", None), ("CH04_S10_1-september", 16, "1 SEPTEMBER 2000", "DAY 34 / 108"), ("CH04_S16_day-39", 11, None, "DAY 39 / 108"), ("CH04_S19_27-september", 16, "27 SEPTEMBER 2000", "DAY 60 / 108"),
     ("CH05_S00_day-60", 21, None, "DAY 60 / 108"), ("CH05_S12_1991", 10, "1991", None), ("CH05_S17_july-1991", 12, "JULY 1991", None), ("CH05_S18_10-november-1991", 8, "10 NOVEMBER 1991", None), ("CH05_S22_day-63", 18, None, "DAY 63 / 108"),
     ("CH06_S24_1982", 12, "1982", None), ("CH06_S27_december-1991", 11, "DECEMBER 1991", None), ("CH06_S38_14-october", 10, "14 OCTOBER 2000", "DAY 77 / 108"), ("CH06_S39_16-october", 10, "16 OCTOBER 2000", "DAY 79 / 108"), ("CH06_S49_7-november", 11, "7 NOVEMBER 2000", "DAY 101 / 108"), ("CH07_S00_12-november", 11, "12 NOVEMBER 2000", "DAY 106 / 108"), ("CH07_S02_14-november", 16, "14 NOVEMBER 2000", "DAY 108 / 108"),
     ("CH08_S02_30-july-2000", 14, "SUNDAY, 30 JULY 2000", "ABOUT 8.30 PM"), ("CH08_S12_september-2018", 11, "SEPTEMBER 2018", None), ("CH09_S00_august-2002", 8, "AUGUST 2002", None), ("CH09_M1_25-august-2002", 16, "SUNDAY, 25 AUGUST 2002", None), ("CH10_S01_2003", 8, "2003", None), ("CH10_S04_1989", 12, "1989", None), ("CH10_S10_2004", 12, "2004", None),
     ("CH11_S01_march-2004", 13, "MARCH 2004", None), ("CH11_S12_4-am", 8, None, "4.00 AM"), ("CH11_S12_5-am", 10, None, "5.00 AM"), ("CH11_S12_6-am", 8, None, "6.00 AM"), ("CH11_S16_13-october-2004", 11, "13 OCTOBER 2004", None),
     ("CH12_S03_18-october-2004", 12, "MONDAY, 18 OCTOBER 2004", "10.00 PM"), ("CH12_S06_10-15-pm", 16, None, "10.15 PM"), ("CH12_S06_10-40-pm", 16, None, "10.40 PM"), ("CH12_S07_10-50-pm", 16, None, "10.50 PM"), ("CH12_S07_11-10-pm", 16, None, "11.10 PM"), ("ENDING_S01_20-october-2004", 16, "WEDNESDAY, 20 OCTOBER 2004", "6.35 AM"),
     ("ENDING_S07_2007", 6, "2007", None), ("ENDING_S07_2013", 8, "2013", None), ("ENDING_S07_2016", 8, "2016", None), ("ENDING_S07_2023", 6, "2023", None)]
for name, sec, date, day in L:
    o = os.path.join(OUT, name); tr = os.path.join(o, "tracks"); os.makedirs(tr, exist_ok=True); json.dump({"frames": sec * 24, "pos": {}}, open(os.path.join(tr, "x_track.json"), "w"))
    acv_cards.build([dict(shot="x", date=True, pins=[], under=[], over=[], top=[])], tr, o, cards_only=True, date=(date or "x", day or "x"), fps=24, title=f"Veerappan {name} (build_ch04-12_dates_v1.py)", extra_css=R.CSS + R.theme_css("final") + (N if not date else "") + (D if not day else ""))
open(os.path.join(OUT, "list.txt"), "w", newline="\n").write("".join(f"{n} {s * 24}\n" for n, s, _, _ in L)); print(len(L), "layers,", sum(x[1] for x in L), "s")
