"""Set CH04's and CH05's CUE (line starts) and DUR in _src/ch04-*.html and the CH05 shots built on the PC from the generated scratch VO (rc_common.layout).
Usage: python -I ch04_retime.py      (then build.py + render). Re-run when the real recording replaces the scratch VO."""
import math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rc_common as rc

SRC = Path(__file__).resolve().parent.parent / "_src"
MAP = {"CH04_S01": "ch04-s01-lockdown", "CH04_S02": "ch04-s02-memes", "CH04_S03": "ch04-s03-post", "CH04_S04": "ch04-s04-humma",
       "CH04_S05": "ch04-s05-pile", "CH04_S06": "ch04-s06-call", "CH04_S07": "ch04-s07-flood",
       "CH05_S01": "ch05-s01-another-side", "CH05_S02": "ch05-s02-rebuild", "CH05_S03": "ch05-s03-chart", "CH05_S04": "ch05-s04-craft",
       "CH05_S05": "ch05-s05-slowed", "CH05_S06": "ch05-s06-craft", "CH05_S06C": "ch05-s06c-lottery", "CH05_S07": "ch05-s07-paths", "CH05_S09": "ch05-s09-stage"}
EXTRA = {"ch04-s05-pile": 2.4, "ch04-s07-flood": 2.0}   # picture-only tails: the pile speeding up; "it starts with an idea"

def main():
    for sh in rc.shots():
        name = MAP.get(sh["id"])
        if not name: continue
        lines, end = rc.layout(sh)
        cue = [round(s, 2) for s, _, _, _ in lines]
        dur = math.ceil((end + EXTRA.get(name, 0)) * 24) / 24
        dur = round(dur, 3)
        f = SRC / f"{name}.html"; s = f.read_text(encoding="utf-8")
        s = re.sub(r"/\* CUE \*/ const DUR = [\d.]+, CUE = \[[^\]]*\];", f"/* CUE */ const DUR = {dur}, CUE = [{', '.join(str(c) for c in cue)}];", s)
        s = re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur}"', s)
        f.write_text(s, encoding="utf-8")
        print(f"{name}: {dur:6.2f} s  CUE {cue}")

if __name__ == "__main__":
    main()
