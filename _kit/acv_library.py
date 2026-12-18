"""Find and use the ACVIO Library from any script, on the Mac or the PC (user's library rule, 2026-12-18).

    import sys; sys.path.insert(0, "<...>/ACV-CLAUDE-Tools/motion/_kit"); import acv_library as lib
    lib.LIBRARY                                   # the Library folder on this machine
    lib.path("05 Maps/India (DataMeet)/india-composite.geojson")
    lib.copy_into("04 Vectors and Icons/Simple Icons (brand logos, CC0)/icons/spotify.svg", "<project>/assets/logos")
    lib.find("hdri night")                        # Library files whose path has all these words

From a terminal:  python3 acv_library.py hdri night     (PC: python -I acv_library.py ...)
PC: S:\\ACViO\\Assets\\_Channel Assets\\Library (master).  Mac: ~/ACViO/Assets/_Channel Assets/Library (pulled copy).
Set ACV_LIBRARY to use another place. HyperFrames and Remotion only see files inside their project, so copy_into()
the project's assets/ (HyperFrames) or public/ (Remotion) folder; Blender and Unreal can use path() directly.
"""
import os, shutil, sys


def _find_library():
    for p in (os.environ.get("ACV_LIBRARY"),
              r"S:\ACViO\Assets\_Channel Assets\Library",
              os.path.expanduser("~/ACViO/Assets/_Channel Assets/Library")):
        if p and os.path.isdir(p):
            return p
    return None


LIBRARY = _find_library()


def path(rel):
    """Full path of a file or folder in the Library (rel uses / or \\)."""
    if not LIBRARY:
        raise FileNotFoundError("ACVIO Library not found (PC: S:\\ACViO\\Assets\\_Channel Assets\\Library, "
                                "Mac: ~/ACViO/Assets/_Channel Assets/Library, or set ACV_LIBRARY)")
    p = os.path.join(LIBRARY, *rel.replace("\\", "/").split("/"))
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p


def copy_into(rel, dest_dir):
    """Copy a Library file or folder into a project folder (skips a file already there with the same size)."""
    src = path(rel)
    os.makedirs(dest_dir, exist_ok=True)
    dst = os.path.join(dest_dir, os.path.basename(src))
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
    elif not (os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src)):
        shutil.copy2(src, dst)
    return dst


def find(words):
    """Library files (relative paths) whose path contains every word, case ignored."""
    ws = words.lower().split()
    out = []
    for root, _, files in os.walk(LIBRARY or ""):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), LIBRARY)
            if all(w in rel.lower() for w in ws):
                out.append(rel)
    return sorted(out)


if __name__ == "__main__":
    print("Library:", LIBRARY)
    if len(sys.argv) > 1:
        for r in find(" ".join(sys.argv[1:])):
            print(" ", r)
