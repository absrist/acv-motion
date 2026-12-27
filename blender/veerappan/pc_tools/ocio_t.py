import bpy,os,sys
s=bpy.context.scene; print("I view",s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma,s.display_settings.display_device)
import PyOpenColorIO as O; print("I ocio",O.__version__)
d=os.path.join(bpy.utils.resource_path("LOCAL"),"datafiles","colormanagement","config.ocio"); print("I",d,os.path.exists(d)); c=O.Config.CreateFromFile(d); print("I looks",[l.getName() for l in c.getLooks()][:30]); print("I disp",list(c.getDisplays()),list(c.getViews("sRGB"))); print("I role",c.getRoleColorSpace("scene_linear") if hasattr(c,"getRoleColorSpace") else c.getColorSpace("scene_linear").getName())
import OpenImageIO as oiio; print("I oiio",oiio.VERSION_STRING)
