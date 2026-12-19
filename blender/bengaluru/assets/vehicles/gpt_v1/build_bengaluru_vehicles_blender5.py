# Blender 5.x — low-poly Bengaluru traffic asset builder
# Units: metres. Vehicle forward: +X. Z up. Run from Blender's Scripting workspace.
# Creates one joined mesh object per vehicle with body, glass, tyres, trim, lights slots.
import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def mat(name, color):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1.0); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    if bs: bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=.78
    return m
MATS={"body":mat("body | warm white",(.956,.945,.918)),"glass":mat("glass | charcoal",(.055,.062,.066)),
      "tyres":mat("tyres | near black",(.012,.014,.016)),"trim":mat("trim | warm grey",(.61,.59,.55)),
      "lights":mat("lights | terracotta",(.79,.27,.15))}
def box(parts,name,loc,scale,material,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(MATS[material])
    if bevel:
        mod=o.modifiers.new("single segment bevel","BEVEL"); mod.width=bevel; mod.segments=1
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=mod.name)
    parts.append(o); return o
def cyl(parts,name,loc,radius,depth,material,vertices=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
    o=bpy.context.object; o.name=name; o.rotation_euler[0]=math.radians(90); o.data.materials.append(MATS[material]); parts.append(o); return o
def ico(parts,name,loc,scale,material):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(MATS[material]); parts.append(o); return o
def finish(parts,name,length):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join()
    obj=bpy.context.object; obj.name=name
    # Rebuild material slots in the exact requested order and preserve polygon assignments.
    old_materials=list(obj.data.materials)
    old_names=[m.name if m else "" for m in old_materials]
    old_poly_names=[old_names[p.material_index] if p.material_index < len(old_names) else "body" for p in obj.data.polygons]
    obj.data.materials.clear()
    for key in ("body","glass","tyres","trim","lights"):
        obj.data.materials.append(MATS[key])
    slot_by_name={MATS[k].name:i for i,k in enumerate(("body","glass","tyres","trim","lights"))}
    for poly,mat_name in zip(obj.data.polygons,old_poly_names):
        poly.material_index=slot_by_name.get(mat_name,0)
    obj["real_length_m"]=length; obj["forward_axis"]="+X"; obj["face_count"]=len(obj.data.polygons)
    for p in obj.data.polygons: p.use_smooth=False
    return obj
def two_wheeler(name,L,W,H,scooter=False):
    p=[]; r=.19 if scooter else .22
    for x in (.32,L-.32): cyl(p,name+"_tyre",(x,0,r),r,.10,"tyres"); cyl(p,name+"_hub",(x,0,r),r*.38,.105,"trim")
    box(p,name+"_body",(L*.52,0,H*.42),(L*.55,W*.36,H*.28),"body",.025)
    box(p,name+"_front_cowl",(L*.18,0,H*.58),(L*.22,W*.60,H*.48),"body",.035)
    box(p,name+"_seat",(L*.56,0,H*.69),(L*.32,W*.42,.10),"glass",.02)
    box(p,name+"_footboard",(L*.54,0,H*.28),(L*.36,W*.70,.07),"trim",.01)
    box(p,name+"_headlamp",(L*.06,0,H*.58),(.055,.12,.07),"lights",.008)
    ico(p,name+"_rider_torso",(L*.48,0,H*.95),(.16,.14,.22),"body")
    ico(p,name+"_rider_helmet",(L*.43,0,H*1.23),(.105,.105,.105),"tyres")
    box(p,name+"_rider_arm",(L*.28,0,H*.88),(.22,.055,.055),"body",.01)
    return finish(p,name,L)
def car(name,L,W,H,suv=False):
    p=[]; r=.34 if suv else .30
    for x in (.72,L-.72):
        for y in (-W*.48,W*.48): cyl(p,name+"_tyre",(x,y,r),r,.13,"tyres")
    box(p,name+"_lower_body",(L*.51,0,r+.28),(L*.96,W*.88,.48),"body",.04)
    roof_h=H-r-.12; roof_len=L*(.48 if suv else .43)
    box(p,name+"_roof",(L*.53,0,roof_h),(roof_len,W*.72,.62 if suv else .48),"body",.03)
    box(p,name+"_windscreen",(L*.29,0,roof_h+.02),(.045,W*.69,.38),"glass")
    box(p,name+"_rear_glass",(L*.76,0,roof_h+.02),(.045,W*.69,.34),"glass")
    box(p,name+"_side_glass_L",(L*.53,-W*.365,roof_h+.02),(roof_len*.72,.025,.34),"glass")
    box(p,name+"_side_glass_R",(L*.53,W*.365,roof_h+.02),(roof_len*.72,.025,.34),"glass")
    box(p,name+"_bumper",(.035,0,.30),(.10,W*.84,.12),"trim",.01)
    box(p,name+"_lamps",(.09,0,.56),(.07,W*.55,.09),"lights",.008)
    return finish(p,name,L)
def auto():
    L=2.70; W=1.35; p=[]; r=.25
    for x in (.38,1.40,2.32): cyl(p,"auto_tyre",(x,0,r),r,.11,"tyres")
    box(p,"auto_chassis",(1.36,0,.55),(2.55,1.25,.42),"body",.03)
    box(p,"auto_roof",(1.47,0,1.60),(1.95,1.22,.12),"body",.02)
    box(p,"auto_front_glass",(.40,0,1.28),(.055,1.05,.55),"glass")
    box(p,"auto_rear_glass",(2.35,0,1.30),(.045,.90,.50),"glass")
    box(p,"auto_side_glass_L",(1.35,-.60,1.28),(1.45,.025,.48),"glass")
    box(p,"auto_side_glass_R",(1.35,.60,1.28),(1.45,.025,.48),"glass")
    box(p,"auto_nose",(.18,0,.72),(.34,1.08,.32),"body",.02)
    box(p,"auto_lamp",(.04,0,.70),(.06,.24,.12),"lights")
    return finish(p,"auto_rickshaw",L)
def bus():
    L=10.50; W=2.50; p=[]; r=.42
    for x in (.95,2.0,8.45,9.55):
        for y in (-W*.49,W*.49): cyl(p,"bus_tyre",(x,y,r),r,.14,"tyres")
    box(p,"bus_body",(L*.50,0,1.62),(L*.98,W*.92,2.45),"body",.05)
    box(p,"bus_front_glass",(.12,0,2.50),(.05,W*.78,.52),"glass")
    box(p,"bus_rear_glass",(L-.12,0,2.50),(.05,W*.78,.42),"glass")
    for i in range(8):
        x=1.25+i*1.10
        for y in (-W*.465,W*.465): box(p,"bus_window",(x,y,2.42),(.83,.025,.55),"glass")
    box(p,"bus_destination_panel",(.08,0,2.95),(.05,.70,.20),"trim")
    box(p,"bus_lamps",(.03,0,.88),(.05,.70,.16),"lights")
    return finish(p,"bmtc_bus",L)
def truck():
    L=6.0; W=2.05; p=[]; r=.36
    for x in (.75,1.65,4.95):
        for y in (-W*.49,W*.49): cyl(p,"truck_tyre",(x,y,r),r,.14,"tyres")
    box(p,"truck_chassis",(L*.52,0,.72),(L*.94,W*.88,.32),"trim",.02)
    box(p,"truck_cargo",(3.75,0,1.55),(4.10,W*.86,1.55),"body",.04)
    box(p,"truck_cab",(.80,0,1.50),(1.45,W*.88,1.50),"body",.04)
    box(p,"truck_windscreen",(.06,0,1.92),(.04,W*.72,.55),"glass")
    box(p,"truck_side_glass_L",(.80,-W*.45,1.92),(.72,.025,.50),"glass")
    box(p,"truck_side_glass_R",(.80,W*.45,1.92),(.72,.025,.50),"glass")
    box(p,"truck_lamps",(.04,0,.94),(.05,.60,.14),"lights")
    return finish(p,"small_goods_truck",L)
two_wheeler("scooter",1.80,.70,1.15,True)
two_wheeler("motorbike",2.10,.78,1.25,False)
auto(); car("hatchback",3.70,1.65,1.45); car("sedan",4.50,1.75,1.45); car("suv",4.80,1.90,1.80,True); bus(); truck()
for obj in [o for o in bpy.context.scene.objects if o.type=="MESH"]:
    bpy.context.view_layer.objects.active=obj; obj.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS'); obj.select_set(False)
print("Built 8 low-poly vehicles. Units metres; Z up; forward +X.")
