import sys, math; sys.path.insert(0, "scripts")
import zshorts as z, bpy
from mathutils import Vector
s = z.reset(540, 960, fps=30, samples=16); z.look(s, mblur=False)
bg = bpy.data.worlds.new("w"); s.world = bg; bg.use_nodes = True; bg.node_tree.nodes["Background"].inputs[0].default_value = (0.02,0.02,0.03,1)
z.sun(elev=40, azim=200, strength=3.0)
names = sys.argv[2:]
x = 0
for n in names:
    r = z.prop(z.ph_model(n)); bpy.context.view_layer.update()
    lo, hi = z._world_bounds(z._descendants(r)); print(n, "size", [round(v,3) for v in (hi-lo)], flush=True)
    sc = 1.0 / max((hi-lo).z, 1e-6); r.scale = (sc,)*3; bpy.context.view_layer.update()
    lo, hi = z._world_bounds(z._descendants(r)); r.location = Vector((x - (lo.x+hi.x)/2, -(lo.y+hi.y)/2, -lo.z)); x += 1.4
cd = bpy.data.cameras.new("c"); cd.lens = 40; cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam
cam.location = ((x-1.4)/2, -5.0 - 0.8*len(names), 0.6); cam.rotation_euler = (math.radians(90), 0, 0)
s.render.resolution_x, s.render.resolution_y = 360 * max(1, len(names)//2), 360
bpy.ops.mesh.primitive_plane_add(size=30, location=(0,0,0)); 
s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
