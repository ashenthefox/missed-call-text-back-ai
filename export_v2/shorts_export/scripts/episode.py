"""Episode 1: 'The Barrel'. 4 shots x 2 s @24fps = 192 frames.
usage: python episode.py qa|stills|anim <outdir> <w> <h> <spp> [start end]
"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zshorts as z
import bpy

mode, out = sys.argv[1], sys.argv[2]
w, h, smp = (int(x) for x in sys.argv[3:6])
N, A = 192, os.environ["ZS_CACHE"]
SHOTS = [(1, 48), (49, 96), (97, 144), (145, 192)]
random.seed(7)

s = z.reset(w, h, fps=24, samples=smp)
z.look(s)
z.sky(z.ph_hdri("abandoned_parking"), strength=1.0, rot_deg=0)
z.fog()
z.ground(z.ph_tex("asphalt_02"), size=400, tile=150)

P = z.ph_model
z.facade(P("modular_urban_apartments_facade"), -24, 24, 11.0, floors=3)
for x in (-8.1, 0, 8.1):
    z.prop(P("modular_chainlink_fence"), loc=(x, 4.6, 0))
z.prop(P("covered_car"), loc=(6.5, 2.9, 0), rot_z=90)
z.prop(P("covered_car"), loc=(-9.5, 3.2, 0), rot_z=88)
for x in (-3.0, 3.2):
    z.prop(P("fire_hydrant"), loc=(x, 2.0, 0), rot_z=random.uniform(0, 360))
z.prop(P("metal_trash_can"), loc=(1.2, 2.6, 0), rot_z=20)
z.prop(P("utility_box_01"), loc=(-1.0, 3.6, 0), rot_z=10)
for x in (-11, 11):
    z.prop(P("street_lamp_01"), loc=(x, 2.2, 0))
for i, (x, y) in enumerate([(0.4, 3.4), (0.9, 3.0), (-0.2, 3.1), (-6.0, 2.4), (-6.6, 2.9)]):
    z.prop(P("Barrel_01"), loc=(x, y, 0), rot_z=i * 40)
for x in (-12, -10.4, -8.8, 8.8, 10.4):
    z.prop(P("concrete_road_barrier"), loc=(x, -6.8, 0), rot_z=3)

hero = z.character(f"{A}/q_animatedmen/FBX/Male_Casual.fbx", action="Run", total_frames=N)
z.key_path(hero, [(1, (-14, 0, 0)), (N, (14, 0, 0))])
barrel, R = z.rolling_barrel(P("Barrel_01"), 5.0, [(1, -24.0), (N, -24.0 + 4.5 * (N - 1) / 24)])

z.camera_shot(hero, [(1, (2.8, -1.2, 0.4)), (48, (2.0, -0.9, 0.55))], 1, 48, "S1_front_low", lens=22, shake=0.035, aim_height=1.1)
z.camera_shot(hero, [(49, (0.8, -3.6, 1.0)), (96, (-0.5, -3.2, 1.0))], 49, 96, "S2_side_track", lens=32, shake=0.04)
z.camera_shot(hero, [(97, (-10.0, -1.0, 5.2)), (144, (-8.5, -0.6, 4.6))], 97, 144, "S3_high_behind", lens=50, shake=0.05, aim_height=0.5)
z.camera_shot(hero, [(145, (10.0, -3.0, 0.4)), (192, (10.0, -3.0, 0.4))], 145, 192, "S4_static_low", lens=20, shake=0.015, rel=False)

meshes = [o for o in z._descendants(hero) if o.type == "MESH"]
if mode == "qa":
    print("QA facing dots (want > 0.95):", {f: z.qa_facing(hero, f) for f in (5, 40, 80, 120, 160, 190)})
    frames = [8, 28, 44, 56, 76, 92, 104, 124, 140, 152, 170, 186]
    for f in frames:
        r = z.qa_framing(meshes, f); frac = round(r[4] - r[3], 2)
        flag = "WARN too small" if (f <= 144 and frac < 0.30) else ("WARN out of frame" if (f <= 144 and (r[1] < 0.02 or r[2] > 0.98)) else "ok")
        print("QA framing", f, r, "height", frac, flag)
    z.render_stills(out, frames)
elif mode == "stills":
    z.render_stills(out, [int(x) for x in sys.argv[6:]])
else:
    a, b = int(sys.argv[6]), int(sys.argv[7])
    z.render(out, a, b, step=2)
print("DONE", mode)
