"""Short: why a tape measure hook wobbles (true zero hook, slides exactly its own thickness). usage: short_tape.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py). RULES v7: calm camera (no shake); demo shot S2 = giant hook slides by its own thickness.
Object lane. Hero: Poly Haven measuring_tape_01 (CC0) in the last shot; shots 1-6 show a GIANT procedural blade + hook (not to scale: the hook thickness is exaggerated)."""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo11"); LOOK_ID = "L3-studio-white"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 1.5; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S3": T["out"]["start"] - 0.10, "S4": T["in"]["start"] - 0.10,
       "S5": T["gap"]["start"] - 0.10, "S6": T["bend"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
t_wobble = W_("hook", "wobble", 1.2)
t_slides = W_("answer", "slides", 1.3); t_thick = W_("answer", "thickness", 2.2)
t_pull = W_("out", "pull", 1.6); t_slout = W_("out", "slides", 2.0); t_out = W_("out", "out", 2.4)
t_wall = W_("in", "wall", 1.4); t_slin = W_("in", "slides", 1.8); t_in = W_("in", "in", 2.2)
t_sixt = W_("gap", ("sixteenth", "16th"), 1.4); t_short = W_("gap", "short", 4.0)
t_drop = W_("bend", "drop", 0.1); t_bend = W_("bend", "bend", 1.3); t_zero = W_("bend", "zero", 2.3); t_gone = W_("bend", "gone", 2.8)
t_flaw = W_("twist", "flaw", 1.8); t_right = W_("twist", "right", 3.0)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_wobble, t_thick, t_out, t_in, t_short, t_bend, t_right]; NU = [t_wobble, t_thick, t_out, t_in, t_sixt, t_bend, t_right]
    ZM = [[t_wobble, 0.18, 1.20], [t_thick, 0.16, 1.12], [t_out, 0.16, 1.12], [t_in, 0.16, 1.12], [t_sixt, 0.16, 1.12], [t_bend, 0.16, 1.14], [t_right, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta.json", "w")); sys.exit()
import zshorts as z, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
LOOK = next(l for l in json.load(open("/home/claude/host/pipeline/looks.json")) if l["id"] == LOOK_ID)
ACC = tuple(LOOK["accent"]); NUMC = tuple(LOOK["number_color"]); LIME = (0.45, 0.95, 0.10); RED = (1.0, 0.12, 0.08)
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(LOOK["hdri"]), strength=LOOK["hdri_strength"], rot_deg=float(os.environ.get("SKY_ROT", 20)))
SUN = LOOK["sun"]; z.sun(elev=SUN["elev"], azim=float(os.environ.get("SUN_AZ", SUN["azim"])), strength=SUN["strength"], color=tuple(SUN["color"]), angle=2.5)
floor = z.ground(z.ph_tex("brushed_concrete_03"), size=400, tile=60)
WOOD = z.ph_tex("brown_planks_03")
# ---------------- helpers
def mat(name, col, rough=0.35, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m
def cube(center, size, material, parent=None, bevel=0.0, rot=(0, 0, 0)):
    """box at world `center` (parent must sit at the origin unrotated). Origin stays at the box centre; only the scale is baked so keyframes/pivots work."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size; o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2
    o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def cylY(center, r, h, material, parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=center); o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0); o.data.materials.append(material)
    if parent is not None: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); s.collection.objects.link(e); e.location = loc
    if parent is not None: e.parent = parent
    return e
def key_loc(ob, pairs):
    for f, p in pairs: ob.location = p; ob.keyframe_insert("location", frame=f)
def key_scale(ob, pairs):
    for f, k in pairs:
        ob.scale = k if isinstance(k, tuple) else (k,) * 3; ob.keyframe_insert("scale", frame=f)
def key_rotz(ob, pairs):
    for f, d in pairs: ob.rotation_euler.z = math.radians(d); ob.keyframe_insert("rotation_euler", frame=f)
def emit_key(m, pairs, color=None):
    b = m.node_tree.nodes["Principled BSDF"]
    if color: b.inputs["Emission Color"].default_value = (*color, 1)
    for f, v in pairs: b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def table(cx, cy, w=1.6, d=0.8, h=0.85):
    top = z.block((cx, cy, h - 0.03), (w, d, 0.06), WOOD, tile=0.5)
    for sx in (-1, 1):
        for sy in (-1, 1): z.block((cx + sx * (w / 2 - 0.05), cy + sy * (d / 2 - 0.05), (h - 0.06) / 2), (0.07, 0.07, h - 0.06), WOOD, tile=0.5)
    return top
PEND = []
def num(txt, shot, t_in, hold=1.6, wf=0.6, color=NUMC, screen_y=0.80):
    hold = min(hold, (SHOT[shot][1] - fr(t_in)) / FPS - 0.10); PEND.append((txt, shot, t_in, hold, wf, color, screen_y))
def btext(txt, loc, size, color=(0.02, 0.02, 0.02)):
    cu = bpy.data.curves.new("b_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.001; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("b_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat("bt_" + txt, color, 0.6)); return ob
# ---------------- giant tape segment (1 inch of blade = BW; hook thickness TT exaggerated). Reference state: blade end at X, hook IN (tab spans [X-TT, X]).
BW = 0.30; TT = 0.03; ZB = 0.85; ZC = ZB + BW / 2; TABH = 0.345; RV = 0.012; SLOTS = (0.07, 0.17)
STEEL = mat("steel", (0.90, 0.92, 0.95), 0.20, 1.0); YEL = mat("blade", (0.97, 0.74, 0.03), 0.33, 0.15); BLK = mat("tick", (0.02, 0.02, 0.02), 0.6)
SLOTM = mat("slot", (0.03, 0.03, 0.035), 0.5); RIV = mat("rivet", (0.62, 0.64, 0.68), 0.3, 1.0)
def seg(X, L=1.5, ticks=True):
    """returns (blade_root, hook_root, tab_pivot, tab_mat). Move roots along x with keyframes (offsets from the reference state)."""
    br = empty("blade_root"); hr = empty("hook_root")
    cube((X + L / 2, 0.0, ZC), (L, 0.006, BW), YEL, br, bevel=0.0015)
    zero = X - TT
    if ticks:
        for i in range(1, int(L / (BW / 8))):
            xt = zero + i * BW / 8
            if xt < X + 0.01 or xt > X + L - 0.02: continue
            h = 0.15 if i % 8 == 0 else 0.11 if i % 4 == 0 else 0.075 if i % 2 == 0 else 0.045
            cube((xt, -0.0035, ZB + BW - h / 2 - 0.004), (0.0032, 0.001, h), BLK, br)
            if i % 8 == 0: btext(str(i // 8), (xt + 0.030, -0.0045, ZB + BW - 0.200), 0.070).parent = br
    for cx in SLOTS: cylY((X + cx - TT / 2, -0.0135, ZC), RV, 0.008, RIV, br)
    pv = empty("tab_pivot", (X - TT / 2, 0.04, ZB + 0.005), hr)                                  # the bent tab leans around its foot
    tab = cube((X - TT / 2, 0.04, ZB + TABH / 2 + 0.005), (TT, 0.14, TABH), STEEL, pv, bevel=0.002); tab.location = Vector((0, 0, TABH / 2))
    cube((X + 0.10, -0.0085, ZC), (0.20, 0.004, 0.105), STEEL, hr, bevel=0.0015)
    cube((X - TT / 2 + 0.0, -0.0085, ZC), (TT, 0.004, 0.105), STEEL, hr)                          # the tang runs up into the tab
    for cx in SLOTS: cube((X + cx, -0.0112, ZC), (2 * RV + TT, 0.001, 2 * RV * 0.95), SLOTM, hr)
    return br, hr, pv, tab
def slide(root, pairs):                                                                       # (time_s, x_offset) -> eased move keys
    for t, dx in pairs: key_loc(root, [(fr(t), (dx, 0.0, 0.0))])
def glide(root, t0, dur, a, b):                                                                # ease-in-out slide from offset a to b
    f0, f1 = fr(t0), fr(t0 + dur)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(f1 - f0, 1); e = u * u * (3 - 2 * u); root.location = (a + (b - a) * e, 0.0, 0.0); root.keyframe_insert("location", frame=f)
def hold_at(root, f, v):
    root.location = (v, 0.0, 0.0); root.keyframe_insert("location", frame=f)
# =============================================================== S1 (x=0): the hook wobbles
S1X = 0.0
table(S1X + 0.55, 0.1, 1.9, 0.9)
b1, h1, pv1, tab1 = seg(S1X)
hold_at(h1, 1, 0.0); a1, b1_ = SHOT["S1"]; f = fr(t_wobble) - 8; k = 0
while f < b1_ - 6:                                                                          # rapid back-and-forth wobble, then settle
    hold_at(h1, f, -TT if k % 2 == 0 else 0.0); f += 3; k += 1
hold_at(h1, f, 0.0); hold_at(h1, b1_ + 1, 0.0)
num("WOBBLE?", "S1", t_wobble, hold=9.0, wf=0.60)
# =============================================================== S2 (x=20): DEMO, the hook slides exactly its own thickness (magenta ghost = same size)
S2X = 20.0
table(S2X + 0.55, 0.1, 1.9, 0.9)
b2, h2, pv2, tab2 = seg(S2X)
ghost_m = mat("ghost", ACC, 0.4, emit=(ACC, 0.0)); cube((S2X - 1.5 * TT, 0.045, ZB + TABH / 2 + 0.005), (TT, 0.10, TABH), ghost_m)
emit_key(ghost_m, [(fr(T["answer"]["start"]), 0.0), (fr(t_slides) - 4, 2.6), (fr(t_thick) + 20, 2.6)])
glide(h2, T["answer"]["start"] - 0.1, 0.05, 0.0, 0.0)
glide(h2, t_slides - 0.05, 0.40, 0.0, -TT)                                                  # IN -> OUT (fills the magenta slot)
glide(h2, t_slides + 0.95, 0.35, -TT, 0.0)                                                  # back IN
glide(h2, t_thick - 0.30, 0.35, 0.0, -TT)                                                   # OUT again on the word "thickness"
glide(h2, t_thick + 0.60, 0.30, -TT, -TT)
num("ITS THICKNESS", "S2", t_thick, hold=2.2, wf=0.62, color=NUMC)
# =============================================================== S3 (x=40): hooked over an edge and pulled: the hook slides OUT
S3X = 40.0
table(S3X + 0.55, 0.1, 1.9, 0.9)
b3, h3, pv3, tab3 = seg(S3X)
board = z.block((S3X + 0.65, 0.155, ZB + 0.20), (1.30, 0.30, 0.40), WOOD, tile=0.5)           # board end face sits at x = S3X (touching the tab)
hold_at(h3, 1, 0.0); hold_at(b3, 1, 0.0)
glide(b3, t_pull, 0.45, 0.0, TT)                                                            # the tape is pulled away; the hooked tab stays on the edge
glide(b3, t_pull + 0.45, 0.2, TT, TT)
num("SLIDES OUT", "S3", t_out - 0.35, hold=2.4, wf=0.62)
# =============================================================== S4 (x=60): pushed against a wall: the hook slides IN
S4X = 60.0
table(S4X + 0.55, 0.1, 1.9, 0.9)
b4, h4, pv4, tab4 = seg(S4X)
wall = cube((S4X - TT - 0.45, 0.20, ZB + 0.55), (0.90, 0.60, 1.10), mat("wall", (0.45, 0.46, 0.50), 0.7))
hold_at(h4, 1, 0.0); hold_at(b4, 1, TT)
glide(b4, t_slin - 0.1, 0.45, TT, 0.0)                                                      # pushed toward the wall; the tab stays on the wall
num("SLIDES IN", "S4", t_in - 0.35, hold=2.2, wf=0.62)
# =============================================================== S5 (x=80): about 1/16 inch; the first inch mark starts that short
S5X = 80.0
table(S5X + 0.55, 0.1, 1.9, 0.9)
b5, h5, pv5, tab5 = seg(S5X)
gap_m = mat("gapbar", NUMC, 0.4, emit=(NUMC, 0.0))                                           # magenta bracket over the hook thickness (the 1/16 gap)
cube((S5X - TT / 2, -0.03, ZB + BW + 0.085), (TT, 0.004, 0.012), gap_m)
for xe in (S5X - TT, S5X): cube((xe, -0.03, ZB + BW + 0.085), (0.005, 0.004, 0.060), gap_m)
emit_key(gap_m, [(fr(t_sixt) - 3, 0.0), (fr(t_sixt) + 3, 3.0), (fr(t_short) + 40, 3.0)])
num("1/16 IN", "S5", t_sixt - 0.1, hold=2.6, wf=0.58)
num("STARTS SHORT", "S5", t_short - 0.35, hold=1.5, wf=0.62, color=ACC)
# =============================================================== S6 (x=100): drop it, the hook bends, true zero is gone
S6X = 100.0
table(S6X + 0.55, 0.1, 1.9, 0.9)
b6, h6, pv6, tab6 = seg(S6X)
bend_m = tab6.data.materials[0].copy(); tab6.data.materials[0] = bend_m
def zkey(root, pairs):
    for f_, dz in pairs: root.location = (0.0, 0.0, dz); root.keyframe_insert("location", frame=f_)
fd0, fd1 = fr(t_drop + 0.35), fr(t_bend - 0.02)                                                 # lifted, then falls (free-fall curve) onto the bench and bounces once
fall = [(1, 0.40), (fd0, 0.40)] + [(fd0 + k, 0.40 * (1 - (k / max(fd1 - fd0, 1)) ** 2)) for k in range(1, fd1 - fd0)] + [(fd1, 0.0), (fd1 + 3, 0.035), (fd1 + 6, 0.0)]
zkey(b6, fall); zkey(h6, fall)
fb = fr(t_bend)
for f_, d_ in ((1, 0.0), (fb - 1, 0.0), (fb + 3, -30.0), (fb + 6, -24.0)): pv6.rotation_euler.y = math.radians(d_); pv6.keyframe_insert("rotation_euler", frame=f_)
emit_key(bend_m, [(fb - 1, 0.0), (fb + 3, 0.9), (fb + 16, 0.5)], color=RED)
zline = cube((S6X - TT, -0.02, ZC), (0.004, 0.004, BW * 1.15), mat("zline", NUMC, 0.4, emit=(NUMC, 3.0)))        # the true-zero line
key_scale(zline, [(1, 0.001), (fr(t_zero) - 1, 0.001), (fr(t_zero) + 4, (1.0, 1.0, 1.0))])
xa = cube((S6X - TT, -0.03, ZC), (0.28, 0.012, 0.012), mat("xr", RED, 0.4, emit=(RED, 2.0)), rot=(0, math.radians(45), 0))
xb = cube((S6X - TT, -0.03, ZC), (0.28, 0.012, 0.012), mat("xr2", RED, 0.4, emit=(RED, 2.0)), rot=(0, math.radians(-45), 0))
for xo in (xa, xb): key_scale(xo, [(1, 0.001), (fr(t_gone) - 2, 0.001), (fr(t_gone) + 3, 1.2), (fr(t_gone) + 6, 1.0)])
num("BENT HOOK", "S6", t_bend, hold=2.2, wf=0.62, color=(1.0, 0.25, 0.12))
# =============================================================== S7 (x=120): the real tape, the wobble is why it measures right
S7X = 120.0
table(S7X, 0.0, 1.6, 0.9)
hero = z.prop(z.ph_model("measuring_tape_01")); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
HK = 0.36 / max(hi.z - lo.z, 1e-6); hero.scale = (HK,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
hero.location = Vector((S7X - (lo.x + hi.x) / 2, 0.0 - (lo.y + hi.y) / 2, 0.85 - lo.z)); hero.rotation_euler.z = 0.0
tick = empty("check", (S7X + 0.02, 0.0, 1.27))
for dx_, dz_, ln, rz in ((-0.07, -0.02, 0.11, 48.0), (0.04, 0.02, 0.22, -42.0)):
    c_ = cube((dx_, 0.0, dz_), (ln, 0.035, 0.035), mat("lime", LIME, 0.4, emit=(LIME, 1.6)), tick, bevel=0.006, rot=(0, math.radians(rz), 0))
key_scale(tick, [(1, 0.001), (fr(t_right) - 1, 0.001), (fr(t_right) + 4, 1.0), (fr(t_right) + 8, 0.8)])
num("TRUE ZERO", "S7", t_flaw, hold=max(0.6, min(1.8, t_right - t_flaw - 0.1)), wf=0.58, color=NUMC)
num("MEASURES RIGHT", "S7", t_right + 0.15, hold=9.0, wf=0.62, color=(0.55, 1.0, 0.15), screen_y=0.82)
# ================= cameras (one per shot, bound by markers). NO shake.
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
CAMS = {}; CAMD = {}
def cam_shot(name, posf, aimf, lens=30, fstop=3.2):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); cam.location = Vector(posf(u, f)); cam.keyframe_insert("location", frame=f); aim.location = aimf(u, f); aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam; CAMS[name] = cam; CAMD[name] = (Vector(posf(0.5, 0)) - Vector(aimf(0.5, 0))).length
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((S1X - 0.10, -0.80, 1.18), (S1X - 0.02, -0.68, 1.12)), mv((S1X + 0.02, 0.0, 1.02), (S1X + 0.03, 0.0, 1.02)), lens=38, fstop=6.0)
cam_shot("S2", mv((S2X - 0.16, -0.78, 1.17), (S2X - 0.05, -0.66, 1.12)), mv((S2X + 0.02, 0.0, 1.03), (S2X + 0.02, 0.0, 1.03)), lens=40, fstop=8.0)
cam_shot("S3", mv((S3X + 0.05, -0.80, 1.18), (S3X + 0.10, -0.68, 1.12)), mv((S3X + 0.05, 0.05, 1.03), (S3X + 0.06, 0.05, 1.03)), lens=40, fstop=8.0)
cam_shot("S4", mv((S4X + 0.05, -0.80, 1.18), (S4X + 0.02, -0.68, 1.12)), mv((S4X - 0.02, 0.05, 1.03), (S4X - 0.01, 0.05, 1.03)), lens=40, fstop=8.0)
cam_shot("S5", mv((S5X + 0.05, -0.80, 1.28), (S5X + 0.10, -0.70, 1.22)), mv((S5X + 0.10, 0.0, 1.06), (S5X + 0.12, 0.0, 1.06)), lens=40, fstop=8.0)
cam_shot("S6", mv((S6X + 0.0, -0.98, 1.20), (S6X + 0.06, -0.85, 1.14)), mv((S6X + 0.02, 0.0, 1.00), (S6X + 0.03, 0.0, 1.02)), lens=40, fstop=8.0)
cam_shot("S7", mv((S7X + 0.32, -1.12, 0.98), (S7X + 0.24, -1.00, 1.16)), mv((S7X, 0.0, 1.03), (S7X + 0.0, 0.0, 1.07)), lens=34, fstop=9.0)
# ================= camera-parented 3D text (inside the frustum by construction)
from bpy_extras.object_utils import world_to_camera_view
def build_text(txt, shot, t_in, hold, wf, color, screen_y):
    cam = CAMS[shot]; depth = max(0.45, CAMD[shot] * (0.45 if shot == "S4" else 0.85)); hold = max(hold, 0.5)
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.bevel_depth = 0.006; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]
    ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = wf / max(wid, 1e-6); ob["key_fit"] = fit
    m = bpy.data.materials.new("mt_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in); fh = f0 + int(hold * FPS)
    cu2 = bpy.data.curves.new("o_" + txt, "FONT"); cu2.body = txt; cu2.size = 0.2; cu2.extrude = 0.016; cu2.bevel_depth = 0.014; cu2.align_x = "CENTER"; cu2.align_y = "CENTER"
    ob2 = bpy.data.objects.new("o_" + txt, cu2); s.collection.objects.link(ob2); ob2.parent = cam; ob2.location = (ob.location.x, ob.location.y, ob.location.z - 0.03 * fit)
    m2 = bpy.data.materials.new("mo_" + txt); m2.use_nodes = True; nt2 = m2.node_tree; nt2.nodes.clear(); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (0.02, 0.02, 0.03, 1); e2.inputs["Strength"].default_value = 1.0
    o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); nt2.links.new(e2.outputs[0], o2.inputs[0]); cu2.materials.append(m2)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (fh, fit), (fh + 3, .001)):
        for t_ in (ob, ob2): t_.scale = (max(v, .001),) * 3; t_.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; ob2.scale = (.001,) * 3
for spec in PEND: build_text(*spec)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
