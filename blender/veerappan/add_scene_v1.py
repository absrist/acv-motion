"""Puts a new, packed scene on the shared render list (PC, 2 Jan 2027).
  python -X utf8 -I add_scene_v1.py NAME FRAMES Mac|PC|any "FOLDER" [first=5] [w=40]      NAME.blend must lie in renders/final; it's copied into the queue's scenes folder on S: (sizes compared), then the entry is written
The Mac fetches the scene file by itself. Only after the user's yes: `next` gives the scene out at once."""
import sys, os, json, shutil
n, fr, who, fo = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; kw = dict(a.split("=") for a in sys.argv[5:]); H = os.path.dirname(os.path.abspath(__file__)); Q = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/scenes/"
assert who in ("Mac", "PC", "any"); a, b = f"{H}/renders/final/{n}.blend", Q + n + ".blend"; assert os.path.exists(a), a; P = H + "/render_queue_27dec.json"; L = json.load(open(P, encoding="utf8")); assert not any(e["name"] == n for e in L), "on the list already"
shutil.copyfile(a, b); assert os.path.getsize(a) == os.path.getsize(b); e = {"name": n, "frames": fr, "w": float(kw.get("w", 40)), "who": who, "folder": fo, "first": int(kw.get("first", 5)), "noise": kw.get("noise", ".05")}
L.append(e); t = P + ".new"; open(t, "w", encoding="utf8", newline="\n").write(json.dumps(L, indent=0, ensure_ascii=False)); os.replace(t, P); print("on the list:", e)
