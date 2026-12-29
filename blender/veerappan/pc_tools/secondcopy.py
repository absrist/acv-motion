# second copy of every clean master (and nothing else): S: 05 Videos/Masters 10-bit -> C: …/veerappan/masters second copy. Never overwrites; every file is compared byte by byte afterwards. Run again any time: only new ones are copied
import os, shutil, hashlib, time
from concurrent.futures import ThreadPoolExecutor
A = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Masters 10-bit"; B = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/masters second copy"; t0 = time.time()
L = [os.path.relpath(os.path.join(d, f), A).replace("\\", "/") for d, ds, fs in os.walk(A) for f in fs if f.lower().endswith(".mov")]
def h(p):
    m = hashlib.blake2b(digest_size=16)
    with open(p, "rb") as x:
        for b in iter(lambda: x.read(8 << 20), b""): m.update(b)
    return m.hexdigest()
def one(q):
    a, b = A + "/" + q, B + "/" + q; os.makedirs(os.path.dirname(b), exist_ok=True); new = not os.path.exists(b)
    if new: shutil.copyfile(a, b + ".part"); os.rename(b + ".part", b)
    return q, new, os.path.getsize(a), h(a) == h(b)
with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, sorted(L)))
bad = [r[0] for r in R if not r[3]]; print("masters", len(R), "| new copies", sum(r[1] for r in R), "| %.2f GB" % (sum(r[2] for r in R) / 1e9), "| the same byte by byte:", len(R) - len(bad), "| not the same:", bad, "| %.0f s" % (time.time() - t0))
