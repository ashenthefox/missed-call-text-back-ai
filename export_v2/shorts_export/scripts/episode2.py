"""The Last Barrel. usage: episode2.py plan | qa|stills|anim <outdir> <w> <h> <spp> [start end | frames...]"""
import sys, os, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 24; T = {t["id"]: t for t in json.load(open("vo3/timings.json"))}
def odd(f): return f + (f % 2 == 0)
def fr(t): return odd(int(round(t * FPS)) + 1)           # cut frames are ODD (render step 2 starts on odd frames)
CUTS = [("S1", 0.0), ("S2", T["back"]["start"] - 0.12), ("S3a", T["esc1"]["start"] - 0.12), ("S3b", T["esc1"]["start"] + 1.8),
        ("S4", T["esc2"]["start"] - 0.12), ("S5", T["peak"]["start"] - 0.12), ("S6", T["calm"]["start"] - 0.12),
        ("S7a", T["turn"]["start"] - 0.12), ("S7b", T["turn"]["start"] + 1.45), ("S8a", T["twist"]["start"] - 0.12), ("S8b", T["twist"]["start"] + 1.5)]
END_T = T["twist"]["end"] + 0.8
CF = [fr(t) for _, t in CUTS]; N = odd(int(round(END_T * FPS)) + 1)
SH = {n: (CF[i], (CF[i + 1] - 1) if i + 1 < len(CF) else N) for i, (n, _) in enumerate(CUTS)}
if sys.argv[1] == "plan":
    print("N", N, "cuts", ",".join(map(str, CF)));  [print(n, a, b, "frames@12fps:", (b - a) // 2 + 1) for n, (a, b) in SH.items()]; sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A, P = z.CACHE, z.ph_model; random.seed(11)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s)
z.sky(z.ph_hdri("abandoned_parking"), strength=0.7, rot_deg=0); z.sun(elev=15, azim=205, strength=4.5, color=(1.0, 0.80, 0.58), angle=2.5)
if not os.environ.get("ZS_NOFOG"): z.fog(density=0.004)
z.ground(z.ph_tex("asphalt_02"), size=500, tile=200)
z.facade(P("modular_urban_apartments_facade"), -34, 38, 11.0, floors=3)
for i, x in enumerate(range(-34, 40, 8)): z.prop(P("modular_chainlink_fence"), loc=(x + 0.5, 5.3, 0))
for x, rz in ((-20, 90), (-2, 88), (17, 91), (30, 90)): z.prop(P("covered_car"), loc=(x, 7.2, 0), rot_z=rz)
for i, x in enumerate(range(-30, 36, 11)): z.prop(P("fire_hydrant"), loc=(x, 4.5, 0), rot_z=random.uniform(0, 360))
for x in range(-33, 38, 18): z.prop(P("street_lamp_01"), loc=(x, 4.5, 0))
for x in (-14, 8, 24): z.prop(P("metal_trash_can"), loc=(x, 4.6, 0), rot_z=random.uniform(0, 360))
for x in (-8, 21): z.prop(P("utility_box_01"), loc=(x, 4.7, 0), rot_z=180)
XS = 29.5; WALL_X = XS + 1.9
z.block((WALL_X + 0.4, 2.5, 3.0), (0.8, 21.0, 6.0), z.ph_tex("brick_wall_001"))
# ---- hero
CS, f_stop = SH["S6"][0], SH["S6"][0] - 2          # last run frame (odd); teleport/turn happens on the unrendered even frame between
VH = 3.8; X0 = XS - VH * (f_stop - 1) / FPS
hero = z.character_seq(f"{A}/q_animatedmen/FBX/Male_Casual.fbx", [("Run", 1, f_stop + 0.99), ("Idle", f_stop + 1, N + 12)], height=1.8)
z.key_path(hero, [(1, (X0, 0, 0)), (f_stop, (XS, 0, 0))])
fc = hero["facing"]; rot_run = hero.rotation_euler.z
hero.rotation_euler.z = rot_run; hero.keyframe_insert("rotation_euler", frame=f_stop)   # hold the run heading until the turn
hero.location = (XS, 0.30, hero.location.z); hero.rotation_euler.z = math.pi - fc
for f in (f_stop + 1, N): hero.keyframe_insert("location", frame=f); hero.keyframe_insert("rotation_euler", frame=f)
# ---- "He closed his eyes": the eye material turns skin-coloured on the unrendered frame between S5 and S6
em = bpy.data.materials["Eyes"].node_tree.nodes["Principled BSDF"].inputs["Base Color"]; dark = tuple(em.default_value)
em.default_value = dark; em.keyframe_insert("default_value", frame=f_stop)
em.default_value = (0.5, 0.32, 0.17, 1.0); em.keyframe_insert("default_value", frame=f_stop + 1)
# ---- barrels: lanes are measured from the real model
tmpl, R = z.barrel_template(P("Barrel_01"), 1.0); lo, hi = z._world_bounds(z._descendants(tmpl)); L = hi.y - lo.y; z.hide_tree(tmpl)
AISLE = L + 0.04; GAP = 0.06; lanes = [sg * (AISLE / 2 + L / 2 + k * (L + GAP)) for k in range(4) for sg in (1, -1)]
pitch = 2 * R + 0.06; print("barrel R", round(R, 3), "L", round(L, 3), "lanes", [round(v, 2) for v in lanes], flush=True)
spawn = [(X0 - 3.0 - random.uniform(0, 7.5), "back") for _ in range(28)]
a0 = X0 + 14.0; spawn += [(a0 + k * (22.5 - a0) / 31 + random.uniform(-0.25, 0.25), "ahead") for k in range(32)]
spawn.sort(key=lambda t: -t[0]); roll_P = []
for idx, (x0, kind) in enumerate(spawn):
    lane, rank = lanes[idx % 8], idx // 8; xf = XS - rank * pitch
    vmax = random.uniform(3.62, 3.78) if kind == "back" else random.uniform(3.5, 3.72)
    f0 = 1 if kind == "back" else int(round(1 + FPS * (x0 + 0.8 - X0) / VH))
    ks = z.sim_roll(x0, xf, f0, v0=vmax if kind == "back" else 0.0, vmax=vmax); fl = sorted(ks); keep = {f: ks[f] for i, f in enumerate(fl) if i % 2 == 0 or f == fl[-1]}
    roll_P.append(z.roll_instance(tmpl, R, x0, lane, keep))
# ---- the last barrel (glowing, rolls down the aisle) 
f8 = SH["S8a"][0]; gx0 = XS - 7.0; gxf = XS - 0.22 - R - 0.03
gk = z.sim_roll(gx0, gxf, f8, v0=2.4, vmax=3.0, acc=4.0, dec=3.2); G = z.roll_instance(tmpl, R, gx0, 0.0, gk, frame_first=f8, glow=(0.25, 1.0, 0.35))
for f in (1, f8 - 2):
    G.location = (gx0, 0.0, -50.0); G.keyframe_insert("location", frame=f)
ld = bpy.data.lights.new("glowL", "POINT"); ld.energy = 35; ld.color = (0.3, 1.0, 0.4); ld.shadow_soft_size = 0.3
lo_ = bpy.data.objects.new("glowL", ld); bpy.context.scene.collection.objects.link(lo_); lo_.parent = G; lo_.location = (0, 0, 1.1)
# ---- cameras (one per shot, cut with markers)
def cam(name, keys, lens, shake=0.03, aim=1.0, rel=True, follow=None, fstop=2.8):
    a, b = SH[name]; ks = [(a + int(round((b - a) * u)), p) for u, p in keys]; ks[0] = (a, ks[0][1]); ks[-1] = (b, ks[-1][1])
    return z.camera_shot(follow or hero, ks, a, b, name, lens=lens, shake=shake, aim_height=aim, rel=rel, fstop=fstop)
cam("S1", [(0, (2.8, -1.0, 0.40)), (1, (2.0, -0.7, 0.55))], 24, 0.035, 1.05)
cam("S2", [(0, (-2.5, -7.0, 3.0)), (1, (1.0, -6.6, 3.3))], 28, 0.02, 0.9)
cam("S3a", [(0, (0.8, -5.0, 0.9)), (1, (-0.4, -4.8, 1.0))], 32, 0.04, 1.0)
cam("S3b", [(0, (-9.0, -1.0, 5.0)), (1, (-7.5, -0.6, 4.4))], 45, 0.05, 0.5)
cam("S4", [(0, (6.0, -8.5, 2.5)), (1, (1.0, -8.0, 2.8))], 24, 0.02, 0.8)
cam("S5", [(0, (XS - 15.0, -4.9, 1.0)), (1, (XS - 15.0, -4.9, 1.0))], 30, 0.02, 1.0, rel=False)
cam("S6", [(0, (-2.2, 0.0, 1.55)), (1, (-1.45, 0.0, 1.55))], 70, 0.006, 1.62, fstop=2.0)
cam("S7a", [(0, (XS - 12.5, 0.0, 0.50)), (1, (XS - 10.5, 0.0, 0.55))], 32, 0.012, 1.0, rel=False)
cam("S7b", [(0, (-1.15, 0.0, 0.17)), (1, (-1.15, 0.0, 0.17))], 45, 0.004, 0.15, fstop=2.0)
cam("S8a", [(0, (XS - 11.0, 0.0, 0.32)), (1, (XS - 11.0, 0.0, 0.32))], 35, 0.008, R, rel=False, follow=G)
cam("S8b", [(0, (-1.5, 0.0, 2.0)), (1, (-0.9, 0.1, 1.5))], 40, 0.006, 0.1, fstop=2.8)
meshes = [o for o in z._descendants(hero) if o.type == "MESH"]
if mode == "qa": print("HERO MESHES", [(o.name, [m.name for m in o.data.materials]) for o in meshes])
if mode == "qa":
    print("QA facing run (want >0.95):", {f: z.qa_facing(hero, f) for f in (5, 41, 101, 201, 301)})
    fr_list = [a + (b - a) // 3 for a, b in SH.values()] + [SH["S8b"][1] - 4, SH["S7b"][0] + 6]
    for f in fr_list:
        r = z.qa_framing(meshes, f); hf = round(r[4] - r[3], 2); s.frame_set(f); c = s.camera.location
        near = min(((c.x - p.location.x) ** 2 + (c.y - p.location.y) ** 2) ** .5 for p in roll_P)
        print("QA", f, r[0], "hero_h", hf, "cam_xyz", [round(v, 1) for v in c], "nearest_barrel", round(near, 2), "WARN-in-barrel" if near < 0.6 and c.z < 1.0 else "")
    z.render_stills(out, sorted(set(fr_list)))
elif mode == "stills": z.render_stills(out, [int(x) for x in sys.argv[6:]])
else: z.render(out, int(sys.argv[6]), int(sys.argv[7]), step=2)
