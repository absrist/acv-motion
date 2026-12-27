def edit(p, pairs):
    b=open(p,"rb").read(); crlf=b"\r\n" in b; t=b.decode("utf8").replace("\r\n","\n")
    for o,n in pairs:
        assert t.count(o)==1,(t.count(o),o[:90]); t=t.replace(o,n)
    open(p,"wb").write((t.replace("\n","\r\n") if crlf else t).encode("utf8"))
V="C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"
