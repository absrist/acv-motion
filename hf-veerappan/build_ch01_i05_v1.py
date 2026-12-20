"""Veerappan Chapter I, I-05: Krishna is told (Mac, 2026-12-20). Overlay only (transparent page -> ProRes 4444 MOV),
comped in Premiere over the I-05 plate (chapter1/build_i05_city_v1.py: Bengaluru at night from high up, 20 s).

Facts (shot list I-05, kidnap doc step 7): when S. M. Krishna was told differs between accounts: about 1.30 am in one
newspaper report, about 3 am in a book. Both say they met him at about 4 am, and the police wrote down her account.
On screen (final card system, fewer words, no source numbers): one versions card A / B, then one event card.
Day count: 30 Jul 2000 = DAY 1, so the early hours of 31 Jul = DAY 2 / 108.

  python3 -I build_ch01_i05_v1.py   -> ch01-final/I05-overlay/index.html
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "_kit"))
import acv_cards, acv_routes as R  # noqa: E402

FPS, NF = 24, 480
SHOT = "CH01_I05_city_night"
CARD = (1848, 132)

sc = dict(shot=SHOT, ver="v1", date=True, pins=[], under=[],
          over=[],
          top=[R.vcard("v1", *CARD, [("A", "About 1.30 am", None, False), ("B", "About 3 am", None, False)],
                       head="Krishna is told &middot; accounts differ", start=2.0, at=[0.5, 1.7], out=10.8),
               R.ecard("e1", *CARD, "They meet him at about 4 am", "The police write down her account", start=11.6)])

if __name__ == "__main__":
    proj = os.path.join(HERE, "ch01-final", "I05-overlay")
    tracks = os.path.join(proj, "tracks"); os.makedirs(tracks, exist_ok=True)
    json.dump({"frames": NF, "pos": {}}, open(os.path.join(tracks, SHOT + "_track.json"), "w"))
    path, total = acv_cards.build([sc], tracks, proj, date=("31 July 2000", "DAY 2 / 108"), fps=FPS, cards_only=True,
                                  title="Veerappan CH01 I-05 Krishna is told (build_ch01_i05_v1.py)",
                                  extra_css=R.CSS + R.theme_css("final"))
    print("built", path, round(total, 2), "s")
