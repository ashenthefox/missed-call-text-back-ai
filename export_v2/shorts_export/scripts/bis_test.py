import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zshorts as z, bpy
flags = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else set()
hdri = "abandoned_parking" if "hdri2" in flags else "kloofendal_48d_partly_cloudy_puresky"
s = z.reset(135, 240, samples=4)
if "look" in flags:
    vs = s.view_settings; vs.view_transform = "AgX"
if "cyc" in flags:
    c = s.cycles; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.volume_bounces=1
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 8.0
if "mb" in flags:
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.5
z.sky(z.ph_hdri(hdri))
if "fog" in flags: z.fog()
z.ground(z.ph_tex("asphalt_02"), size=400, tile=150)
z.prop(z.ph_model("Barrel_01"), loc=(0, 3, 0))
cd = bpy.data.cameras.new("c"); cd.lens = 24
cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam)
cam.location = (0, -3, 1.2); cam.rotation_euler = (math.radians(88), 0, 0); s.camera = cam
z.render_stills(sys.argv[1], [1], prefix="b_")
vs = s.view_settings
for cand in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
    try:
        vs.look = cand; print("LOOK_OK", cand); break
    except Exception as e:
        print("LOOK_FAIL", cand, str(e)[:80])
