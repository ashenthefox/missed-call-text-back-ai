import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import zshorts as z, bpy
from mathutils import Vector
s = z.reset(540, 960, fps=30, samples=16); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == "L1-dusk-lot")
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=20)
z.sun(elev=LOOK["sun"]["elev"], azim=LOOK["sun"]["azim"], strength=LOOK["sun"]["strength"], color=tuple(LOOK["sun"]["color"]), angle=2.5)
z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
h = z.prop(z.ph_model("metal_jerrycan_green")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
print("BOUNDS", tuple(lo), tuple(hi))
h.scale = (0.5 / max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z),) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
h.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(h))
print("FINAL", tuple(lo), tuple(hi))
cd = bpy.data.cameras.new("c"); cd.lens = 32; cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam
cam.location = (1.0, -2.2, 0.9)
aim = Vector((0, 0, 0.28)); cam.rotation_euler = (aim - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
