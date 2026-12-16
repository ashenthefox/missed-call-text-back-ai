import sys, os, time, math
sys.path.insert(0, "/home/claude/work/scripts")
import zshorts as z, bpy
A, P = z.CACHE, z.ph_model
W, H, SPP, ENG = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
DN = os.environ.get('DN','1')=='1'
s = z.reset(W, H, fps=60, samples=SPP); z.look(s, mblur=False)
z.sky(z.ph_hdri("abandoned_parking"), strength=0.7); z.sun(elev=15, azim=205, strength=4.5, color=(1.0,0.8,0.58), angle=2.5)
z.ground(z.ph_tex("asphalt_02"), size=500, tile=200)
pass
for x in (-8, 4): z.prop(P("fire_hydrant"), loc=(x, 4.5, 0))
z.prop(P("covered_car"), loc=(0, 7.2, 0), rot_z=90)
h = z.character(f"{A}/q_animatedmen/FBX/Male_Casual.fbx", "Run", 1.8, 60)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam)
cam.location = (3, -6, 1.6); cam.rotation_euler = (math.radians(86), 0, math.radians(20)); s.camera = cam
s.cycles.use_denoising = DN
Q=os.environ.get('DQ')
if Q:
    s.cycles.denoising_quality=Q
IP=os.environ.get('DI')
if IP: s.cycles.denoising_input_passes=IP
print('opts', s.cycles.denoising_quality, s.cycles.denoising_input_passes)
if ENG == "EEVEE":
    s.render.engine = "BLENDER_EEVEE"
s.render.use_persistent_data = True
TS=[]
bpy.app.handlers.render_post.append(lambda *a: TS.append(time.time()))
t = time.time(); s.frame_set(5)
s.render.filepath = f"/home/claude/work/out/bench60_{ENG}_{W}_{SPP}.png"; bpy.ops.render.render(write_still=True); print("FIRST", round(time.time()-t,1))
t = time.time()
s.frame_start, s.frame_end, s.frame_step = 9, 20, 1; s.render.filepath='/home/claude/work/out/bench60/f_'; bpy.ops.render.render(animation=True)
print("MARGINAL", [round(b-a,1) for a,b in zip(TS,TS[1:])])
print("AVG", ENG, W, H, SPP, round((time.time()-t)/6, 2), "s/frame")
