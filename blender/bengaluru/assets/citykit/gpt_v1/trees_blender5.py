# Blender 5.x | Faceted Bengaluru tree library
# Units: metres; Z up. Each tree is a joined low-poly mesh with crown/crown_shade/trunk slots.
import bpy, math, random
from mathutils import Vector

TREE_TYPES=("rain_tree","gulmohar","neem","coconut_palm","ashoka","silver_oak")
SIZES={"small":.65,"medium":1.0,"large":1.45}
COLORS={"crown":(0.29,.62,.20,1),"crown_shade":(.20,.43,.15,1),"trunk":(.30,.22,.15,1)}

def _tree_mat(name,rgba):
    m=bpy.data.materials.get("BLR tree | "+name) or bpy.data.materials.new("BLR tree | "+name)
    m.diffuse_color=rgba; m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    if bs: bs.inputs["Base Color"].default_value=rgba; bs.inputs["Roughness"].default_value=.9
    return m

def _ico(name,loc,scale,mat,sub=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat); return o

def _cylinder(name,loc,radius,depth,mat,verts=7):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(mat); return o

def build_tree(tree_type="rain_tree", size="medium", location=(0,0,0), seed=1):
    """Build and return a faceted tree object. tree_type: rain_tree, gulmohar, neem,
    coconut_palm, ashoka, silver_oak. size: small, medium, large."""
    if tree_type not in TREE_TYPES: raise ValueError("Unknown tree_type: "+tree_type)
    if size not in SIZES: raise ValueError("size must be small, medium or large")
    random.seed(seed); s=SIZES[size]; x,y,z=location
    mats={k:_tree_mat(k,v) for k,v in COLORS.items()}; parts=[]
    height={"rain_tree":5.4,"gulmohar":6.2,"neem":5.7,"coconut_palm":7.0,"ashoka":7.0,"silver_oak":8.0}[tree_type]*s
    trunk_h=height*({"rain_tree":.43,"gulmohar":.52,"neem":.50,"coconut_palm":.72,"ashoka":.78,"silver_oak":.72}[tree_type])
    trunk_r=.13*s if tree_type not in ("coconut_palm","ashoka") else .10*s
    parts.append(_cylinder("trunk",(x,y,z+trunk_h/2),trunk_r,trunk_h,mats["trunk"],6))
    if tree_type=="coconut_palm":
        # leaning segmented trunk and radial fronds, simplified as tapered leaf blades
        for i in range(9):
            a=2*math.pi*i/9
            dx,dy=math.cos(a),math.sin(a)
            start=(x,y,z+trunk_h); end=(x+dx*1.7*s,y+dy*1.7*s,z+height)
            mid=((start[0]+end[0])/2,(start[1]+end[1])/2,(start[2]+end[2])/2)
            leaf=_ico("palm_frond",mid,(.22*s,.60*s,.10*s),mats["crown"],1)
            leaf.rotation_euler[2]=a; parts.append(leaf)
        parts.append(_ico("coconut_crown",(x,y,z+trunk_h),(0.42*s,0.42*s,.38*s),mats["crown_shade"],0))
    else:
        radius={"rain_tree":2.35,"gulmohar":2.0,"neem":1.8,"ashoka":.62,"silver_oak":1.25}[tree_type]*s
        if tree_type=="rain_tree":
            for i in range(7):
                a=2*math.pi*i/7
                parts.append(_ico("umbrella_crown",(x+math.cos(a)*radius*.48,y+math.sin(a)*radius*.48,z+trunk_h+height*.15),(radius*.66,radius*.62,height*.18),mats["crown"] if i%2 else mats["crown_shade"],0))
        elif tree_type=="ashoka":
            for i in range(5):
                zz=trunk_h+(height-trunk_h)*(i+.5)/5
                parts.append(_ico("columnar_foliage",(x,y,z+zz),(radius*(.58+.10*(i%2)),radius*(.58+.10*(i%2)),height*.16),mats["crown"] if i%2 else mats["crown_shade"],0))
        else:
            clusters=5 if tree_type=="gulmohar" else 6
            for i in range(clusters):
                a=2*math.pi*i/clusters
                rr=radius*(.42 if tree_type=="neem" else .55)
                parts.append(_ico("faceted_crown",(x+math.cos(a)*rr,y+math.sin(a)*rr,z+trunk_h+height*.12),(radius*.62,radius*.58,height*.24),mats["crown"] if i%2 else mats["crown_shade"],0))
            parts.append(_ico("crown_core",(x,y,z+trunk_h+height*.18),(radius*.58,radius*.58,height*.25),mats["crown"],0))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join()
    ob=bpy.context.object; ob.name=f"BLR_tree_{tree_type}_{size}"
    # Rebuild exact material slots and keep face assignments
    old=list(ob.data.materials); names=[m.name if m else "" for m in old]
    face_names=[names[p.material_index] if p.material_index<len(names) else "" for p in ob.data.polygons]
    ob.data.materials.clear()
    for k in ("crown","crown_shade","trunk"): ob.data.materials.append(mats[k])
    idx={mats[k].name:i for i,k in enumerate(("crown","crown_shade","trunk"))}
    for p,n in zip(ob.data.polygons,face_names):
        p.material_index=next((i for i,k in enumerate(("crown","crown_shade","trunk")) if mats[k].name==n),0)
    ob["tree_type"]=tree_type; ob["size"]=size
    return ob
