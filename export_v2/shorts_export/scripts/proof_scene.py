"""Proof short: CC0 runner (Quaternius) + CC0 Poly Haven world, tracking handheld camera.
usage: python proof_scene.py <mode: stills|anim> <outdir> [w h samples]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import zshorts as z

mode, out = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 270
h = int(sys.argv[4]) if len(sys.argv) > 4 else 480
smp = int(sys.argv[5]) if len(sys.argv) > 5 else 6
N = 96

z.reset(w, h, fps=24, samples=smp)
z.sky(z.ph_hdri("kloofendal_48d_partly_cloudy_puresky"), strength=1.0)
z.ground(z.ph_tex("asphalt_02"), tile=30)
for i, (aid, loc, rz) in enumerate([("Barrel_01", (1.2, 1.8, 0), 20), ("Barrel_01", (-2.0, 2.4, 0), 70),
                                      ("barrel_03", (4.0, 1.6, 0), 0)]):
    z.prop(z.ph_model(aid), loc=loc, rot_z=rz)

runner = z.character("/home/claude/work/assets/q_animatedmen/FBX/Male_Casual.fbx", action="Run", total_frames=N)
z.key_path(runner, [(1, (-8, 0, 0)), (N, (8, 0, 0))], face=True, yaw_offset=0)
z.camera(runner, [(1, (-9, -3.4, 0.8)), (48, (0, -3.0, 1.1)), (N, (6, -2.4, 1.6))], lens=24, shake=0.05, aim_height=1.0, f_end=N)

if mode == "stills":
    z.render_stills(out, [1, 30, 60, 90])
else:
    z.render(out, 1, N, step=2)
print("DONE", mode)
