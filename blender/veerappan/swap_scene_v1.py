"""A better version of a scene takes the place of the old one in the render list (same frames, same weight, same order), the old one goes on skip.
  python -I swap_scene_v1.py OLD NEW "why"      (run it in this folder, after NEW.blend lies in renders/final and in the queue's scenes folder)"""
import json, os, subprocess, sys
OLD, NEW, WHY = sys.argv[1:4]; H = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(H, "render_queue_27dec.json"); D = json.load(open(P, encoding="utf8")); L = D["scenes"] if isinstance(D, dict) else D
i = next(k for k, r in enumerate(L) if r["name"] == OLD); assert not any(r["name"] == NEW for r in L), "it is on the list already"
r = dict(L[i]); r["name"] = NEW; L.insert(i + 1, r); open(P, "w", encoding="utf8", newline="\n").write(json.dumps(D, indent=0, ensure_ascii=False)); print("added", r); subprocess.run([sys.executable, "-I", os.path.join(H, "render_queue_v1.py"), "skip", OLD, WHY], cwd=H, check=True)
