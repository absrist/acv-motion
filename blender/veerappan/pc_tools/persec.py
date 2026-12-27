import os,glob
R="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/renders/"
F={"CH08_A_slips_v1":100,"CH08_G_list_v1":72,"CH08_B_form_v1":384,"CH08_C_court-office_v1":384,"CH06_A_desk_v1":384,"CH06_G_desk-day_v1":240,"CH12_F_two-stacks_v1":480,"CH05_S13_tap_v1":384,"CH05_S12_gopinatham-roofs_v1":480,"CH05_S16_track-hills_v1":384,"CH05_S04_farm-day_v1":384,"CH04_S12_stream_v1":384,"CH05_S01_camp-night_v1":384,"CH05_S09_search_v2":384,"CH05_S08_lantern_v3":384}
tot=0
for n,k in F.items():
    f=sorted(glob.glob(R+n+"_frames/f_*.png"),key=os.path.getmtime)
    if len(f)<2: print(f"{n:34s} {k:4d} frames   not timed yet ({len(f)})"); continue
    t=[os.path.getmtime(p) for p in f]; d=sorted(b-a for a,b in zip(t,t[1:])); s=d[len(d)//2]; h=s*(k-len(f))/3600; tot+=h; print(f"{n:34s} {k:4d} frames  {len(f):4d} done  {s:6.1f} s/frame  {h:5.1f} h left")
print("total",round(tot,1),"h")
