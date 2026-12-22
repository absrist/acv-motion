"""More rewind sounds to compare with v1 (user, 22 Dec: "Sounds okay, can we get a few more so we have something to compare").
All for the LONG rewind: STOP at frame 0, winding from frame 8, PLAY on frame 106. The picked one also gets a short and a forward version."""
import json, os
OUT = os.path.dirname(os.path.abspath(__file__)); A, P = round(8 / 24, 3), round(106 / 24, 3); D = round(P - A, 3)
arc = lambda lo, top, end: [[0, lo], [D * .3, top * .6], [D * .72, top], [D, end]]
lev = lambda a=-12, z=-9: [[0, a], [D * .2, -1], [D * .8, 0], [D, z]]
run = dict(at=A, fade_in=.05, fade_out=.10)
O = {
 "option2_squeaky": ("a cassette rewinding with the squeaky chatter of the voices on it", [        # the garble you hear when the head stays on the tape
    {"sound": "switch/push", "pitch": -5, "at": 0, "gain": -1}, {"sound": "lock/latch", "pitch": -4, "at": .03, "gain": -9, "lowpass": 5000},
    {"sound": "cafe/busy", "dur": 14, "cut": [2, 11.5], "pitch": 12, "reverse": True, "highpass": 700, "lowpass": 7000, "gain": -2, "spin": {"rate": [7, 15], "depth": .55, "shape": "smooth"}, "level": lev(-14, -10), **run},
    {"sound": "vacuum/cleaner", "dur": D, "pitch": -2, "gain": -13, "lowpass": 2400, "bend": arc(-6, 5, -5), "level": lev(), **run},
    {"sound": "switch/push", "pitch": -3, "at": P, "gain": 0}, {"sound": "lock/latch", "pitch": -2, "at": P + .02, "gain": -7, "lowpass": 6000}]),
 "option3_heavy_deck": ("a big old tape deck stopped, rewinding with a low motor, then PLAY", [
    {"sound": "lock/latch", "pitch": -9, "at": 0, "gain": -1}, {"sound": "dumbbell/place", "pitch": -5, "at": .01, "gain": -8, "lowpass": 1800},
    {"sound": "vacuum/cleaner", "dur": D, "pitch": -13, "gain": -5, "lowpass": 1100, "bend": arc(-6, 4, -7), "level": lev(), **run},
    {"sound": "bicycle/freewheel", "cut": [.1, 2.4], "pitch": -1, "at": A, "gain": -10, "lowpass": 3500, "bend": [[0, -5], [2.2, 3]], "fade_in": .1, "fade_out": .2},
    {"sound": "bicycle/freewheel", "cut": [.1, 2.3], "pitch": 2, "at": A + 2.0, "gain": -10, "lowpass": 3500, "bend": [[0, 0], [1.2, 2], [2.1, -7]], "fade_in": .2, "fade_out": .1},
    {"sound": "lock/latch", "pitch": -7, "at": P - .06, "gain": 0}, {"sound": "dumbbell/place", "pitch": -3, "at": P - .05, "gain": -6, "lowpass": 2200}]),
 "option4_soft_air": ("a soft rush of air, tape hiss swelling, small clicks at both ends", [          # the least literal one, no motor
    {"sound": "pen/click", "pitch": -4, "at": 0, "gain": -3},
    {"source": "noise", "color": "pink", "dur": D, "lowpass": [900, 5200], "highpass": 200, "gain": -5, "level": [[0, -20], [D * .5, -5], [D * .85, 0], [D, -16]], **run},
    {"sound": "vacuum/cleaner", "dur": D, "pitch": 7, "gain": -20, "highpass": 900, "lowpass": 5000, "bend": arc(-5, 5, -4), "level": lev(), **run},
    {"sound": "switch/push", "pitch": -6, "at": P, "gain": -2, "lowpass": 4500}]),
 "option5_vcr": ("a VHS video recorder rewinding, a high thin motor, a chunky mechanism at both ends", [
    {"sound": "switch/push", "pitch": -8, "at": 0, "gain": -1}, {"sound": "lock/latch", "pitch": -6, "at": .08, "gain": -6, "lowpass": 5000},
    *[{"sound": "drill/electric", "seed": k % 2, "cut": [.5, 2.1], "pitch": pi, "at": A + t, "gain": -6, "lowpass": 4800, "highpass": 350, "fade_in": .25, "fade_out": .25} for k, (t, pi) in enumerate([(0, 1), (.95, 3), (1.85, 5), (2.65, 5), (2.75, 4)])],
    {"sound": "vacuum/cleaner", "dur": D, "pitch": 2, "gain": -4, "lowpass": 4200, "highpass": 200, "bend": arc(-4, 4, -5), "level": lev(-12, -8), **run},
    {"sound": "switch/push", "pitch": -6, "at": P, "gain": 0}, {"sound": "lock/latch", "pitch": -5, "at": P + .05, "gain": -5, "lowpass": 5000}])}
for k, (says, L) in O.items(): L = [dict(l, dur=round(l["dur"], 3)) if "dur" in l else l for l in L]; json.dump({"name": k, "says": says, "space": "booth", "dur": round(148 / 24, 3), "layers": L}, open(os.path.join(OUT, f"SWITCH_rewind-long_{k}_v1.json"), "w"), indent=1)
