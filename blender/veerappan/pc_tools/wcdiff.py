"""python -I wcdiff.py OLD.json NEW.json : only what differs between 2 scenes (whatchanged.py)"""
import json, sys
a, b = (json.load(open(p, encoding="utf8")) for p in sys.argv[1:3]); sh = lambda L: " ".join(L[:16]) + (f" ... {len(L)}" if len(L) > 16 else "")
strip = lambda D: {k: v for k, v in D.items() if not k.startswith("key:")}
print("scene", a["scene"], "same" if a["scene"] == b["scene"] else b["scene"], "| unpacked", b["unpacked"], "vol", b["vol"], "lib", b["lib"]); A, B = strip(a), strip(b)
print("  gone:", sh([k for k in A if k not in B])); print("  new:", sh([k for k in B if k not in A])); print("  changed:", sh([k for k in A if k in B and A[k] != B[k] and k != "scene"]))
