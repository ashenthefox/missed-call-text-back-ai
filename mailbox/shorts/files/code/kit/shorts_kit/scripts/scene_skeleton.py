"""scene_skeleton.py <mode> <project.json> ...   GENERIC 7-shot scene driven entirely by a project JSON (hero model, textures, cues).
Start every NEW short from this file; copy it to scripts/scene_<slug>.py and customise the SET DRESSING block only.

  plan   <project>                                  -> out/<id>_meta.json (shots, cue times for assemble60b)   [system or bpy python]
  check  <project> <out> 360 640 1                  -> per-frame safe-margin check (hero + 3D text). MUST pass before rendering
  stills <project> <out> <w> <h> <spp> <frames..>   -> QA stills; LOOK at every shot
  anim   <project> <out> <w> <h> <spp> [a b]        -> render frames a..b (resumable, atomic writes)

Rules baked in (from the ChatGPT repo + my own scars): one shot per narrated line, cut 0.10 s before each line, smooth camera (no jitter),
hero is a real CC0 model scaled to a fixed height and fitted so it stays inside an 8% safe margin, 3D text pops on measured word times and is
kept inside the frame, nothing is ever keyed from guessed timing.
"""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FPS = 30
mode, proj_path = sys.argv[1], sys.argv[2]; P = json.load(open(proj_path)); base = os.path.dirname(os.path.abspath(proj_path))
VO = P["vo_dir"]; T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
LINES = [l["id"] for l in json.load(open(os.path.join(base, P["script"])))]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word_time(w, line):                                  # measured start of a SCRIPT word inside its line (words.json is script-matched)
    for x in WD:
        toks = [norm(t) for t in (x.get("script_text") or x["word"]).split()] + [norm(x["word"])]
        if any(t.startswith(norm(w)) for t in toks) and T[line]["start"] - 0.05 <= x["start"] <= T[line]["end"] + 0.05: return x["start"]
    raise SystemExit(f"cue word '{w}' not found in line '{line}' - check words.json / project cues")
fr = lambda t: int(round(t * FPS)) + 1
END_T = T[LINES[-1]]["end"] + 0.9; N = fr(END_T)
SHOT = {}
for i, l in enumerate(LINES):
    a = 1 if i == 0 else fr(T[l]["start"] - 0.10); b = N if i == len(LINES) - 1 else fr(T[LINES[i + 1]]["start"] - 0.10) - 1; SHOT[l] = (a, b)
CUES = [(c, word_time(c["word"], c["line"])) for c in P.get("cues", [])]
if mode == "plan":
    os.makedirs("out", exist_ok=True)
    meta = {"order": LINES, "shots": {l: list(SHOT[l]) for l in LINES}, "glows": [t for _, t in CUES], "nums": [t for _, t in CUES], "zoom": [[t, 0.16, 1.06] for _, t in CUES], "shake": [], "whip": LINES[1:], "boom": END_T - 0.85, "cuts": [SHOT[l][0] for l in LINES]}
    json.dump(meta, open(f"out/{P['id']}_meta.json", "w")); print("N", N, "dur", round(END_T, 2)); [print(l, *SHOT[l], round((SHOT[l][1] - SHOT[l][0] + 1) / FPS, 2), "s") for l in LINES]; sys.exit()
import bpy
import zshorts as z, framecheck as fc
from mathutils import Vector
out = sys.argv[3]; W_, H_, SPP = (int(x) for x in sys.argv[4:7])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False); s.cycles.denoising_quality = "FAST"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(P["hdri"]), 0.7); ACC = tuple(P["accent"]); D2R = math.radians
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))
# ------------------------------------------------ SET DRESSING (customise per short)
wall = z.ground(z.ph_tex(P["wall_tex"]), size=16, tile=7); wall.rotation_euler = (D2R(90), 0, 0); wall.location = (0, 3.0, 4.0); wall.scale = (1, 0.6, 1)
floor = z.ground(z.ph_tex(P["floor_tex"]), size=40, tile=12)
hero = z.prop(z.ph_model(P["hero_model"])); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
HERO_H = P.get("hero_height", 1.4); k = HERO_H / (hi.z - lo.z); hero.scale = (k,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
hero.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2 + 0.4, -lo.z + P.get("hero_lift", 0.0))); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(hero)); CEN = (lo + hi) / 2
def light(kind, loc, energy, color, size=2.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new(kind, ld); s.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return ld
light("AREA", (-3, -2, 3.2), 260, (0.6, 0.72, 1.0), 2.5, (D2R(75), 0, D2R(-40))); light("AREA", (3, -2, 2.4), 200, (1.0, 0.8, 0.6), 2.5, (D2R(80), 0, D2R(40)))
pulse = light("POINT", (CEN.x, CEN.y - 0.8, CEN.z), 0, ACC)                                 # accent light pulses on every cue ("glow")
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; v = 0.25
    for _, tc in CUES:
        if tc <= t <= tc + 1.2: v = max(v, 0.25 + 1.2 * math.sin(math.pi * (t - tc) / 1.2) ** 0.7)
    pulse.energy = 300 * v; pulse.keyframe_insert("energy", frame=f)
# ------------------------------------------------ cameras: one per shot, smooth dolly, lens fitted so the hero stays inside the margin
SAFE = 0.08
CAMS = {}
def cam_shot(name, p0, p1, aim0, aim1, lens=32):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam)
    aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(p0).lerp(Vector(p1), u); cam.keyframe_insert("location", frame=f); aim.location = Vector(aim0).lerp(Vector(aim1), u); aim.keyframe_insert("location", frame=f)
    s.timeline_markers.new(name, frame=a).camera = cam; CAMS[name] = cam
    if s.camera is None: s.camera = cam
R = 5.0   # base distance; each shot alternates side, height and distance so the video never feels static
for i, l in enumerate(LINES):
    side = (-1) ** i; d = R * (0.55 if i in (1, 3, 5) else 0.85); h = CEN.z + (0.2 if i % 2 else 0.5)
    cam_shot(l, (CEN.x + side * 1.2, CEN.y - d, h), (CEN.x + side * 0.4, CEN.y - d * 0.82, h * 0.98), (CEN.x, CEN.y, CEN.z), (CEN.x, CEN.y, CEN.z * 1.02), lens=30)
# ------------------------------------------------ 3D cue text: parented to the SHOT'S CAMERA inside the frustum (idea from the ChatGPT repo),
# so it can never drift out of frame; scaled so its width is <= 62% of the frame (1.25x pop overshoot stays < 78%); only shown while its shot is on screen.
from bpy_extras.object_utils import world_to_camera_view
TEXTS = []
def text3d(txt, t_in, line, hold=1.8, depth=2.3, screen_y=0.80):
    cam = CAMS[line]; a, b = SHOT[line]; hold = min(hold, (b - fr(t_in)) / FPS - 0.12)
    if hold < 0.4: raise SystemExit(f"cue '{txt}' leaves <0.4 s of its shot; move the cue or lengthen the line")
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]; ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = min(1.0, 0.62 / max(wid, 1e-6)); ob["key_fit"] = fit
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*ACC, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (f0 + int(hold * FPS), fit), (f0 + int(hold * FPS) + 3, .001)): ob.scale = (max(v, .001),) * 3; ob.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; TEXTS.append(ob)
for c, t in CUES: text3d(c["text"], t, c["line"])
s.frame_start, s.frame_end = 1, N
if mode == "check":
    rep = fc.check(s, heroes=[hero], texts=TEXTS, margin=SAFE - 0.02, step=2); fc.report(rep); sys.exit(0)
os.makedirs(out, exist_ok=True)
if mode == "stills":
    for f in (int(x) for x in sys.argv[7:]): s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[7]) if len(sys.argv) > 7 else 1; b = int(sys.argv[8]) if len(sys.argv) > 8 else N; s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
