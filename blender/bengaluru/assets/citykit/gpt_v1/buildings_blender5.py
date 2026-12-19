# Blender 5.x | Bengaluru low-poly building generator
# Units: metres; Z up. Footprint: closed polygon [(x,y), ...] in metres.
# API: build_building(footprint, floors, kind, detail)
import bpy, math, random
from mathutils import Vector

PALETTE = {
    "wall": (0.91, 0.90, 0.86, 1),
    "wall_shade": (0.78, 0.77, 0.73, 1),
    "glass": (0.055, 0.067, 0.071, 1),
    "frame": (0.68, 0.66, 0.61, 1),
    "railing": (0.52, 0.52, 0.49, 1),
    "tank": (0.025, 0.029, 0.031, 1),
    "roof": (0.84, 0.82, 0.77, 1),
}
KINDS = {"apartment","independent_house","office_glass","highrise_tower","shop_row","old_tiled_house"}

def _mat(name, rgba):
    m = bpy.data.materials.get("BLR | " + name) or bpy.data.materials.new("BLR | " + name)
    m.diffuse_color = rgba
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Base Color"].default_value = rgba
        bs.inputs["Roughness"].default_value = .82
    return m

def _materials():
    return {k:_mat(k,v) for k,v in PALETTE.items()}

def _mesh_obj(name, verts, faces, mats, material_ids=None):
    me = bpy.data.meshes.new(name + "Mesh")
    me.from_pydata(verts, [], faces); me.materials.clear()
    # Stable material slot order
    for k in ("wall","wall_shade","glass","frame","railing","tank","roof"):
        me.materials.append(mats[k])
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if material_ids:
        for p, idx in zip(me.polygons, material_ids): p.material_index = idx
    return ob

def _extruded_polygon(name, poly, z0, z1, mats, top_mat=6, side_mat=0):
    n=len(poly); verts=[(x,y,z0) for x,y in poly]+[(x,y,z1) for x,y in poly]
    faces=[tuple(range(n-1,-1,-1)), tuple(range(n,2*n))]
    ids=[side_mat,top_mat]
    for i in range(n):
        j=(i+1)%n; faces.append((i,j,j+n,i+n)); ids.append(side_mat)
    return _mesh_obj(name,verts,faces,mats,ids)

def _bounds(poly):
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    return min(xs),max(xs),min(ys),max(ys)

def _inset(poly, factor=.94):
    cx=sum(x for x,y in poly)/len(poly); cy=sum(y for x,y in poly)/len(poly)
    return [(cx+(x-cx)*factor,cy+(y-cy)*factor) for x,y in poly]

def _add_box(name, loc, dims, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob=bpy.context.object; ob.name=name; ob.dimensions=dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if bevel:
        mod=ob.modifiers.new("soft arris","BEVEL"); mod.width=bevel; mod.segments=1
        bpy.context.view_layer.objects.active=ob
        try: bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception: pass
    return ob

def _facade_detail(poly, floors, mats, kind):
    # Low-profile detail distributed along the footprint's axis-aligned perimeter.
    # Deliberately restrained so dense city blocks remain light.
    minx,maxx,miny,maxy=_bounds(poly); zfloor=3.0
    objs=[]
    # Facade modules along four bounding-box sides; keep components shallow.
    sides=[
        ((minx,(maxy+miny)/2), (maxy-miny), True),
        ((maxx,(maxy+miny)/2), (maxy-miny), True),
        ((minx+(maxx-minx)/2,miny), (maxx-minx), False),
        ((minx+(maxx-minx)/2,maxy), (maxx-minx), False),
    ]
    for side_i,(center,length,vertical) in enumerate(sides):
        count=max(1,min(12,int(length/3.4)))
        step=length/count
        for f in range(floors):
            z=1.25+f*zfloor
            for i in range(count):
                u=(i+.5)*step-length/2
                if vertical: x,y=center[0],center[1]+u
                else: x,y=center[0]+u,center[1]
                if kind in ("apartment","highrise_tower") and (i%3==1 or kind=="highrise_tower"):
                    # balcony slab and simple top rail
                    objs.append(_add_box("balcony_slab",(x,y,z),(min(1.35,step*.82),.72,.10),mats["roof"],.015))
                    rail_y=y+(.34 if side_i in (0,2) else -.34)
                    objs.append(_add_box("balcony_rail",(x,rail_y,z+.48),(min(1.25,step*.76),.035,.82),mats["railing"],.012))
                # Shallow dark window inset and chajja
                win_w=min(1.05,step*.52)
                if vertical:
                    win=_add_box("window_inset",(x+(.055 if side_i==1 else -.055),y,z+.25),(.045,win_w,1.05),mats["glass"],.01)
                    shade=_add_box("chajja",(x,y,z+.86),(.22,win_w+.18,.09),mats["frame"],.01)
                else:
                    win=_add_box("window_inset",(x,y+(.055 if side_i==3 else -.055),z+.25),(win_w,.045,1.05),mats["glass"],.01)
                    shade=_add_box("chajja",(x,y,z+.86),(win_w+.18,.22,.09),mats["frame"],.01)
                objs.extend([win,shade])
    return objs

def build_building(footprint, floors, kind="apartment", detail=0):
    """Create one low-poly building from a closed XY polygon in metres.
    detail=0: shell, parapet, black tank, stair-head room (under 60 faces).
    detail=1: shell plus restrained balconies, chajjas and shallow windows.
    Returns the main shell object; detail pieces are parented to it.
    """
    if kind not in KINDS: raise ValueError("kind must be one of " + ", ".join(sorted(KINDS)))
    if len(footprint)<3: raise ValueError("footprint needs at least 3 XY points")
    poly=[(float(p[0]),float(p[1])) for p in footprint]
    floors=max(1,int(floors)); detail=1 if detail else 0
    mats=_materials()
    height=floors*3.0
    shell=_extruded_polygon("BLR_"+kind,poly,0,height,mats)
    shell["kind"]=kind; shell["floors"]=floors; shell["detail"]=detail
    shell["footprint_area_m2"]=abs(sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))/2)
    minx,maxx,miny,maxy=_bounds(poly); cx=(minx+maxx)/2; cy=(miny+maxy)/2
    # Roof lip/parapet: a low polygon ring, generated as a shallow extrusion.
    inset=_inset(poly,.965)
    parapet=_extruded_polygon("BLR_parapet",poly,height,height+.34,mats,top_mat=6,side_mat=1)
    parapet.parent=shell
    # Rooftop stair head room and black water tank.
    bw=max(.9,(maxx-minx)*.22); bd=max(.9,(maxy-miny)*.22)
    stair=_add_box("BLR_stair_head",(cx-bw*.55,cy,height+.85),(bw,bd,1.7),mats["wall"],.02); stair.parent=shell
    tank_r=max(.32,min(.62,min(maxx-minx,maxy-miny)*.12))
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=tank_r, depth=1.15, location=(cx+bw*.55,cy,height+.92))
    tank=bpy.context.object; tank.name="BLR_rooftop_water_tank"; tank.data.materials.append(mats["tank"]); tank.parent=shell
    # Roof style variants
    if kind=="old_tiled_house":
        roof=_add_box("BLR_tiled_roof_base",(cx,cy,height+.30),((maxx-minx)*.98,(maxy-miny)*.98,.18),mats["wall_shade"],.015); roof.parent=shell
        # two simple pitched planes represented by low-poly wedges
        verts=[(minx,miny,height+.35),(maxx,miny,height+.35),(cx,cy,height+1.45),
               (minx,maxy,height+.35),(maxx,maxy,height+.35)]
        faces=[(0,1,2),(3,2,4)]
        ob=_mesh_obj("BLR_tiled_roof",verts,faces,mats,[1,1]); ob.parent=shell
    if kind=="office_glass":
        shell.data.materials[2]=mats["glass"]
        for p in shell.data.polygons: p.material_index=2 if abs(p.normal.z)<.5 else 6
    if kind=="shop_row":
        # Continuous recessed shopfront at ground level, repeated shutters.
        n=max(1,min(8,int((maxx-minx)/3)))
        for i in range(n):
            x=minx+(i+.5)*(maxx-minx)/n
            shutter=_add_box("BLR_shop_shutter",(x,miny-.035,1.25),((maxx-minx)/n*.78,.07,2.35),mats["wall_shade"],.015); shutter.parent=shell
    if detail==1:
        extras=_facade_detail(poly,floors,mats,kind)
        for ob in extras: ob.parent=shell
    return shell
