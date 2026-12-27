import bpy, os, sys, json
a = sys.argv[sys.argv.index("--") + 1:]; k, n = int(a[0]), int(a[1]); V = "C:/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/blender/veerappan/"; C = "S:/ACViO/Veerappan - The Man The Forest Hid/05 Videos/Blender/Queue VI to the Ending/claims"
L = json.load(open(V + "render_queue_27dec.json", encoding="utf8")); st = set(os.listdir(C)); L = [r for r in L if r["name"] not in st and os.path.exists(V + f"renders/final/{r['name']}.blend")]; out = {}
for r in L[k::n]:
    try: bpy.ops.wm.open_mainfile(filepath=V + f"renders/final/{r['name']}.blend", load_ui=False)
    except Exception as e: print("[scan] ERROR", r["name"], str(e)[:100]); continue
    s = bpy.context.scene; c = s.cycles; hasv = lambda m: m and m.use_nodes and any(x.type in ("PRINCIPLED_VOLUME", "VOLUME_SCATTER", "VOLUME_ABSORPTION") for x in m.node_tree.nodes); t = lambda m: m and m.use_nodes and any(x.type == "BSDF_TRANSPARENT" for x in m.node_tree.nodes)
    vol = [(o.name, [round(v, 1) for v in o.dimensions]) for o in bpy.data.objects if not o.hide_render and ((o.type == "MESH" and any(hasv(m) for m in o.data.materials)) or o.type == "VOLUME")]; w = s.world; wv = bool(w and w.use_nodes and any(x.type in ("PRINCIPLED_VOLUME", "VOLUME_SCATTER") for x in w.node_tree.nodes)); leaf = sorted({m.name for m in bpy.data.materials if m.users and t(m) and "mist" not in m.name.lower() and "halo" not in m.name.lower()}); mist = sum(1 for m in bpy.data.materials if m.users and t(m) and ("mist" in m.name.lower()))
    out[r["name"]] = dict(frames=r["frames"], w=float(r["w"]), who=r["who"], late=r.get("late", 0), vol=vol, world=wv, biased=c.volume_biased, step=c.volume_step_rate, leaves=leaf, mist=mist, lamps=sum(1 for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render), smp=c.samples)
    print("[scan]", r["name"], "VOL" if vol or wv else "-", [v[0] for v in vol][:3], "leaves", len(leaf), "mist", mist, flush=True)
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + f"/scan_{k}.json", "w"), indent=1)
