import ast
p="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/chapter5/build_ch05_gopinatham_v1.py"; s=open(p,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('lambda X, Y: H(X, Y) - .05, soil)','lambda X, Y: H(X, Y) - .05 - .45 * SS((33 - np.abs(X)) / 3) * SS((60 - Y) / 3) * SS((Y + 33) / 3), soil)')
r('E("SUN", "5.2")','E("SUN", "6.4")'); r('(1.0, .74, .44)); s.visible_glossy','(1.0, .72, .40)); s.visible_glossy'); r('E("EXP", ".35")','E("EXP", ".50")')
ast.parse(s); open(p,"w",encoding="utf8",newline="\n").write(s)
