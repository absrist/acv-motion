"""Grade a plate's frames into the MP4 for the edit (acv_grade.encode: x264 crf 12, no grain; grain goes on in the
overlay comp). 2026-12-19, first used for S14 without the moving water (user: "Also keep the older one, just in case").

  python -I encode_plate.py <frames_dir> <out.mp4> [look day_glow] [workers 8]
With the moving water instead: motion/_kit/acv_water.py <frames_dir> <water_dir> <out.mp4> --deliver --grade <look>
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_kit"))

if __name__ == "__main__":                       # Windows: acv_grade.encode's workers re-import this file
    import acv_grade as G
    src, out = sys.argv[1], sys.argv[2]
    look = sys.argv[3] if len(sys.argv) > 3 else "day_glow"
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    print("encoded", *G.encode(src, out, look, workers=workers))
