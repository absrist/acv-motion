# which picture folder is really the finished clip that the film uses? compare 6 pictures (mean difference; about 1.4 = only the clip's grain)
import cv2, numpy as np, glob, os
cv2.setNumThreads(4); G = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/"; R = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/"
T = [("Graphics/CH07 v1/CH07_S02_day-108_walk_v3.mp4", ["CH07_S02_day-108_walk_v2_frames_clean", "CH07_S02_day-108_walk_v2_frames"]), ("Graphics/Cold open v1/INTRO_S04b_farm-people_v1.mp4", ["INTRO_S04b_farm-people_v1_graded", "INTRO_S04b_farm-people_v1_frames"]), ("Graphics/Cold open v1/INTRO_S07_papparapatti_ambulance_road_v2.mp4", ["INTRO_S07_road_v2/graded", "INTRO_S07_road_v2/mist_named", "INTRO_S07_road_v2/mist", "INTRO_S07_road_v2"]), ("Blender/Chapter III v1/CH03_S03_forest-road_v2.mp4", ["CH03_S03_forest-road_v2_frames"]), ("Graphics/CH08 v1/CH08_G_list_v1.mp4", ["CH08_G_list_v1_frames"])]
for clip, D in T:
    c = cv2.VideoCapture(G + clip); n = int(c.get(7)); 
    for d in D:
        L = sorted(glob.glob(R + d + "/*.png")); o = []; dep = ""
        for k in np.linspace(0, min(n, len(L)) - 1, 6).astype(int) if L else []:
            c.set(1, int(k)); ok, y = c.read(); x = cv2.imdecode(np.fromfile(L[k], np.uint8), cv2.IMREAD_UNCHANGED); dep = str(x.dtype) + " " + str(x.shape); x = x[:, :, :3]; x = (x / 257. if x.dtype == np.uint16 else x).astype(np.float32); x = x if x.shape == y.shape else cv2.resize(x, (y.shape[1], y.shape[0])); o.append(round(float(np.abs(cv2.GaussianBlur(x, (0, 0), 3) - cv2.GaussianBlur(y.astype(np.float32), (0, 0), 3)).mean()), 2))
        print(os.path.basename(clip), n, "|", d, len(L), dep, os.path.basename(L[0]) if L else "", o)
