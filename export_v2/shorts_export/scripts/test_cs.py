import sys, os, math; sys.path.insert(0,'scripts')
import zshorts as z, bpy
s = z.reset(540, 960, fps=30, samples=8); z.look(s, mblur=False)
z.sky(z.ph_hdri("kloofendal_48d_partly_cloudy_puresky"), strength=0.8, rot_deg=20); z.sun(elev=45, azim=90, strength=1.2, color=(1,0.95,0.85), angle=2.5)
z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
h = z.prop(z.ph_model("chemistry_set")); bpy.context.view_layer.update()
for o in z._descendants(h): print(o.name, o.type, tuple(round(v,3) for v in o.dimensions), tuple(round(v,3) for v in o.matrix_world.translation), [m.name for m in getattr(o.data,'materials',[])] if o.type=='MESH' else '')
lo, hi = z._world_bounds(z._descendants(h)); print("bounds", lo, hi)
cd = bpy.data.cameras.new("c"); cd.lens = 30; cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam
k = 0.5 / max(hi.x-lo.x, hi.y-lo.y, hi.z-lo.z); h.scale = (k,)*3; bpy.context.view_layer.update()
cam.location = (0.0, -1.0, 0.35); cam.rotation_euler = (math.radians(80), 0, 0)
s.render.filepath = "out/cs_test.png"; bpy.ops.render.render(write_still=True)
