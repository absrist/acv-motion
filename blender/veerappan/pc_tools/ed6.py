import ast
B="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; p="chapter5/build_ch05_gopinatham_v1.py"; s=open(B+p,encoding="utf8").read()
for a,b in [('E("AZ", "140" if SHOT == "S13" else "118")','E("AZ", "166" if SHOT == "S13" else "118")'),('"34" if SHOT == "S13" else "17"','"30" if SHOT == "S13" else "17"'),
 ('mixin(mt, "rut", "#c9bb9d")','mixin(mt, "rut", "#a3967c")'),('"#7a6f5a", "#b7a98c", (.85, .98), .34, nstr=.6); o = K.mesh("ACV_track"','"#6b6250", "#a0937a", (.85, .98), .34, nstr=.6); o = K.mesh("ACV_track"'),
 ('r_ = np.exp(-((np.abs(us) - .40) / .14) ** 2) * np.ones_like(X)','r_ = np.exp(-((np.abs(us) - .40) / .16) ** 2) * np.clip(.55 + .9 * Q.fbm(X, Y, 2.4, 3, 33), 0, .8)')]:
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
ast.parse(s); open(B+p,"w",encoding="utf8",newline="\n").write(s)
