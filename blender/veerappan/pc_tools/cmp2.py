import cv2, numpy as np, glob, os
cv2.setNumThreads(4); G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/"; R = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/"
for clip, d in (("Blender/Chapter III v1/CH03_S03_forest-road_v2.mp4", "CH03_S03_forest-road_v2_frames"), ("Graphics/CH08 v1/CH08_G_list_v1.mp4", "CH08_G_list_v1_frames")):
    c = cv2.VideoCapture(G + clip); n = int(c.get(7)); L = sorted(glob.glob(R + d + "/f_*.png")); o = []
    for k in np.linspace(0, min(n, len(L)) - 1, 6).astype(int):
        c.set(1, int(k)); ok, y = c.read(); x = cv2.imdecode(np.fromfile(L[k], np.uint8), cv2.IMREAD_UNCHANGED)[:, :, :3]; dep = x.dtype; x = (x / 257. if x.dtype == np.uint16 else x).astype(np.float32); s = x.shape; x = x if x.shape == y.shape else cv2.resize(x, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_AREA); o.append(round(float(np.abs(cv2.GaussianBlur(x, (0, 0), 3) - cv2.GaussianBlur(y.astype(np.float32), (0, 0), 3)).mean()), 2))
    print(clip, n, y.shape, "|", d, len(L), dep, s, o)
