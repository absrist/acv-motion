"""Take single functions out of a script that can't be imported (move_people_v1.py and still_people_v1.py run as soon as they are loaded). PC, 27 Dec 2026.
    from borrow import borrow; borrow("figures/move_people_v1.py", "standing dark_face stand cap_on walker body co stop only_him", globals())
The functions then use the names of the scene that borrows them: sc, col, log, gz(x, y), E, PP, W, np, math, os, Vector."""
import ast, os
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def borrow(path, names, into):
    src = open(os.path.join(V, path), encoding="utf-8").read(); want = names.split(); tree = ast.parse(src); got = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in want]; miss = set(want) - {n.name for n in got}
    if miss: raise KeyError(f"not in {path}: {sorted(miss)}")
    exec(compile(ast.Module(body=got, type_ignores=[]), path, "exec"), into)
