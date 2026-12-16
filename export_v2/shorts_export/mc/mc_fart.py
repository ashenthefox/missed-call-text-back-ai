"""'In this town, you must say goodbye to every door' - Minecraft Gelo-format short.
usage: python mc_town.py <outdir> plan|stills|anim [args]
  stills: frame numbers or sN (middle of shot N) or sN:0.2 (fraction)   anim: a b (frame range, resumable)
env: W H SPP FPS VO(dir with timings.json)"""
import bpy, math, json, os, sys, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mc_lib import *
KINDS.update({'grass': ('fgrass_top', 'fgrass_side', 'dirt', 0), 'path': ('dirt',) * 3 + (0,), 'cobble': ('smooth_stone',) * 3 + (0,), 'cyan': ('lime_concrete',) * 3 + (0,), 'lime': ('green_wool',) * 3 + (0,), 'pink': ('brown_wool',) * 3 + (0,), 'orange': ('yellow_wool',) * 3 + (0,), 'yellowc': ('light_gray_wool',) * 3 + (0,)})

W_ = int(os.environ.get('W', 720)); H_ = int(os.environ.get('H', 1280)); SPP = int(os.environ.get('SPP', 4)); FPS = int(os.environ.get('FPS', 30))
VO = os.environ.get('VO', '/home/claude/work/vo30')
out = sys.argv[1]; mode = sys.argv[2]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.diffuse_bounces = 0; sc.cycles.glossy_bounces = 0; sc.cycles.transparent_max_bounces = 8
if LIT:
    sc.cycles.max_bounces = int(os.environ.get('BOUNCES', 1)); sc.cycles.diffuse_bounces = int(os.environ.get('BOUNCES', 1)); sc.cycles.use_denoising = os.environ.get('DENOISE', '1') == '1'; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    try: sc.cycles.denoising_quality = 'FAST'
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'
    sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = float(os.environ.get('SUN', 3.0)); sun_d.angle = math.radians(0.6); sun = bpy.data.objects.new('sun', sun_d); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(58), math.radians(8), math.radians(-35)); sun_d.color = (1.0, 0.96, 0.62)
    rim_d = bpy.data.lights.new('rim', 'SUN'); rim_d.energy = float(os.environ.get('RIM', 1.3)); rim_d.angle = math.radians(2); rim_d.color = (0.85, 1.0, 0.75); rim = bpy.data.objects.new('rim', rim_d); sc.collection.objects.link(rim); rim.rotation_euler = (math.radians(52), math.radians(-8), math.radians(145))
sc.cycles.use_adaptive_sampling = False; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = 1.0
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.display_settings.display_device = 'sRGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W_, H_, 100
sc.render.fps = FPS; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_motion_blur = False

# ---------------------------------------------------------------- sky
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mp = nt.nodes.new('ShaderNodeMapRange'); ramp = nt.nodes.new('ShaderNodeValToRGB')
bg = nt.nodes.new('ShaderNodeBackground'); wo = nt.nodes.new('ShaderNodeOutputWorld')
mp.inputs[1].default_value = -0.15; mp.inputs[2].default_value = 0.85
nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wo.inputs[0])
if LIT:
    lp = nt.nodes.new('ShaderNodeLightPath'); nt.links.new(lp.outputs['Is Camera Ray'], bg.inputs[1])
SKY = {'day': ((0.86, 0.90, 0.42, 1), (0.40, 0.64, 0.40, 1)), 'night': ((0.07, 0.15, 0.10, 1), (0.015, 0.045, 0.035, 1))}
def sky(kind):
    e = ramp.color_ramp.elements; e[0].color = SKY[kind][0]; e[1].color = SKY[kind][1]

# ---------------------------------------------------------------- world layout (blink town)
from PIL import Image, ImageDraw, ImageFont
w = World(); rnd = random.Random(7)
TEXD = os.path.join(HERE, 'tex', 'gen'); os.makedirs(TEXD, exist_ok=True)
FONTP = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def fnt(sz):
    f = ImageFont.truetype(FONTP, sz)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
def pic_eye(d, cx, cy, r, col=(255, 255, 255), pup=(20, 20, 20)):
    d.ellipse((cx - r * 1.5, cy - r * .85, cx + r * 1.5, cy + r * .85), fill=col, outline=(20, 20, 20), width=max(2, r // 8)); d.ellipse((cx - r * .55, cy - r * .55, cx + r * .55, cy + r * .55), fill=pup)
def make_tex(name, W, H, fn):
    p = os.path.join(TEXD, name + '.png')
    im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im); fn(d, W, H); im.save(p); return p
def txt_center(d, W, y, text, size, fill):
    f = fnt(size)
    while d.textlength(text, font=f) > W - 44 and size > 18: size -= 3; f = fnt(size)
    tw = d.textlength(text, font=f); d.text(((W - tw) / 2, y + (0 if size else 0)), text, font=f, fill=fill)
def t_score(d, W, H):
    d.rectangle((0, 0, W, H), fill=(18, 22, 40)); d.rectangle((10, 10, W - 10, H - 10), outline=(255, 214, 10), width=8)
    txt_center(d, W, 14, 'DAYS WITHOUT', 62, (255, 255, 255)); txt_center(d, W, 74, 'ZOMBIES:', 62, (255, 255, 255)); txt_center(d, W, 124, '22,995', 150, (255, 214, 10))
def pic_speech(d, cx, cy, u):
    d.rounded_rectangle((cx - u * 1.5, cy - u * 1.0, cx + u * 1.5, cy + u * .8), int(u * .5), fill=(255, 255, 255), outline=(20, 20, 20), width=max(3, int(u * .12)))
    d.polygon([(cx - u * .6, cy + u * .7), (cx - u * 1.0, cy + u * 1.5), (cx - u * .1, cy + u * .7)], fill=(255, 255, 255), outline=(20, 20, 20))
    for i in (-1, 0, 1): d.ellipse((cx + i * u * .7 - u * .2, cy - u * .2, cx + i * u * .7 + u * .2, cy + u * .2), fill=(20, 20, 20))
def pic_toilet(d, cx, cy, u):
    d.rectangle((cx - u * .9, cy - u * 1.5, cx + u * .9, cy - u * .5), fill=(120, 120, 130), outline=(20, 20, 20), width=max(2, int(u * .1)))
    d.ellipse((cx - u * 1.1, cy - u * .6, cx + u * 1.1, cy + u * .7), fill=(235, 235, 245), outline=(20, 20, 20), width=max(2, int(u * .1))); d.rectangle((cx - u * .5, cy + u * .6, cx + u * .5, cy + u * 1.3), fill=(235, 235, 245), outline=(20, 20, 20), width=max(2, int(u * .1)))
def t_noblink(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); txt_center(d, W, int(H * .14), 'NO', 110, (20, 20, 20)); txt_center(d, W, int(H * .5), 'CANDLES', 62, (20, 20, 20)); d.ellipse((24, 24, W - 24, H - 24), outline=(220, 30, 30), width=W // 12); d.line((W * .22, H * .22, W * .78, H * .78), fill=(220, 30, 30), width=W // 12)
def t_drops(d, W, H):
    d.rectangle((0, 0, W, H), fill=(40, 120, 230)); txt_center(d, W, 20, 'THE WELL', 100, (255, 255, 255)); txt_center(d, W, 150, 'WASH UP', 120, (255, 255, 255)); txt_center(d, W, 280, 'HERE. FREE.', 56, (255, 230, 80))
def t_welcome(d, W, H):
    d.rectangle((0, 0, W, H), fill=(120, 80, 40)); d.rectangle((10, 10, W - 10, H - 10), outline=(255, 230, 160), width=8)
    txt_center(d, W, 40, 'WELCOME TO', 80, (255, 245, 220)); txt_center(d, W, 130, 'WHIFFBURG', 120, (255, 214, 10)); txt_center(d, W, 290, "STAND STILL.", 70, (255, 90, 80))
def t_permit(d, W, H):
    d.rectangle((0, 0, W, H), fill=(240, 240, 240)); d.rectangle((10, 10, W - 10, H - 10), outline=(30, 30, 30), width=8)
    txt_center(d, W, 30, 'GAS ALARM', 110, (30, 30, 30)); txt_center(d, W, 130, 'WELCOME MAT', 70, (200, 30, 30))
    pic_speech(d, 256, 262, 36)
def t_board(d, W, H):
    d.rectangle((0, 0, W, H), fill=(28, 70, 48)); d.rectangle((8, 8, W - 8, H - 8), outline=(150, 100, 50), width=14)
    txt_center(d, W, 34, 'NO LYING', 100, (255, 255, 255)); txt_center(d, W, 150, 'IN CLASS', 88, (255, 255, 255)); txt_center(d, W, 268, 'TRUTH = A+', 62, (255, 214, 10))
def t_clock(d, W, H):
    d.rectangle((0, 0, W, H), fill=(245, 240, 225)); d.ellipse((12, 12, W - 12, H - 12), outline=(40, 30, 20), width=14)
    for i in range(12):
        a = math.radians(i * 30); d.line((W / 2 + math.sin(a) * W * .38, H / 2 - math.cos(a) * H * .38, W / 2 + math.sin(a) * W * .46, H / 2 - math.cos(a) * H * .46), fill=(40, 30, 20), width=10)
    d.line((W / 2, H / 2, W / 2, H * .18), fill=(40, 30, 20), width=16); d.line((W / 2, H / 2, W * .74, H * .56), fill=(40, 30, 20), width=16)
def t_stall_tp(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 245, 230)); d.rectangle((8, 8, W - 8, H - 8), outline=(200, 40, 40), width=10)
    txt_center(d, W, 30, 'BAKERY', 100, (40, 40, 40)); txt_center(d, W, 150, 'HOT BREAD', 100, (200, 40, 40))
def t_stall_pl(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 245, 230)); d.rectangle((8, 8, W - 8, H - 8), outline=(40, 80, 200), width=10)
    txt_center(d, W, 30, 'CLOTHESPINS', 84, (40, 40, 40)); txt_center(d, W, 150, '2 FOR 1', 150, (40, 80, 200))
def t_locked(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 214, 10)); d.rectangle((8, 8, W - 8, H - 8), outline=(20, 20, 20), width=10); txt_center(d, W, 70, 'LOCKED', 130, (20, 20, 20))
def t_rope(d, W, H):
    d.rectangle((0, 0, W, H), fill=(30, 30, 40)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 214, 10), width=8); txt_center(d, W, 40, 'WASH AT OWN RISK', 100, (255, 255, 255))
SIGNS = {}
def sign_tex(key, fn, W=512, H=256): SIGNS[key] = make_tex(key, W, H, fn); return SIGNS[key]
sign_tex('score', t_score, 512, 256); sign_tex('noblink', t_noblink, 256, 256); sign_tex('drops', t_drops, 512, 340); sign_tex('welcome', t_welcome, 512, 384)
sign_tex('stall_tp', t_stall_tp, 512, 256); sign_tex('stall_pl', t_stall_pl, 512, 256); sign_tex('locked', t_locked, 256, 128); sign_tex('rope', t_rope, 512, 200); sign_tex('permit', t_permit, 512, 340); sign_tex('board', t_board, 512, 400); sign_tex('clock', t_clock, 256, 256)
_sm = {}
def sign_mat(key):
    if key not in _sm:
        m = tex_mat(SIGNS[key], False, False, 1.01)
        for n in m.node_tree.nodes:
            if n.bl_idname == 'ShaderNodeTexImage': n.interpolation = 'Linear'
        _sm[key] = m
    return _sm[key]
SIGN_OBJS = []
def sign(key, c, wd, ht, face):
    """plane centred at c=(x,y,z), width wd, height ht, facing: '+y','-y','+x','-x'"""
    x, y, z = c; hw, hh = wd / 2, ht / 2; mb = MB()
    if face == '+y': pts = [(x + hw, y, z - hh), (x - hw, y, z - hh), (x - hw, y, z + hh), (x + hw, y, z + hh)]
    elif face == '-y': pts = [(x - hw, y, z - hh), (x + hw, y, z - hh), (x + hw, y, z + hh), (x - hw, y, z + hh)]
    elif face == '+x': pts = [(x, y - hw, z - hh), (x, y + hw, z - hh), (x, y + hw, z + hh), (x, y - hw, z + hh)]
    else: pts = [(x, y + hw, z - hh), (x, y - hw, z - hh), (x, y - hw, z + hh), (x, y + hw, z + hh)]
    mb.quad(pts, [(0, 0), (1, 0), (1, 1), (0, 1)]); ob = mb.build('sign_' + key, [sign_mat(key)]); SIGN_OBJS.append(ob); return ob
def post_sign(key, x, y, face='-y', size=1.5, z=2.2):
    w.box((x - .08, y - .08, 0), (x + .08, y + .08, z), 'oak_log' if False else 'oak_planks')
    sign(key, (x, y - .12, z), size, size, '-y'); sign(key, (x, y + .12, z), size, size, '+y')

# --- ground: street, square, grass
for x in range(-36, 48):
    for y in range(-2, 3): w.blk(x, y, -1, 'path', 'T'); w.cells.add((x, y))
for x in range(-2, 36):
    for y in range(-19, -3): w.blk(x, y, -1, 'cobble' if (x + y) % 5 else 'stone', 'T'); w.cells.add((x, y))
# --- houses (colourful)
H_N = [(-32, 4, 6, 6, 3, 'N', -29, 'cyan', 'white'), (-24, 4, 6, 7, 3, 'N', -21, 'orange', 'white'), (-12, 4, 6, 6, 3, 'N', -9, 'planks', 'log'), (-4, 4, 6, 6, 3, 'N', -1, 'pink', 'white'),
       (16, 4, 6, 6, 4, 'N', 19, 'lime', 'white'), (24, 4, 7, 6, 3, 'N', 27, 'cyan', 'white'), (34, 4, 6, 7, 3, 'N', 37, 'orange', 'white')]
for (x0, y0, wd, dp, h, fr, dx, wl, cr) in H_N: building(w, x0, y0 - 1, wd, dp, h, fr, dx, wall=wl, corner=cr, roof='spruce', windows=((x0 + 1, 1), (x0 + wd - 2, 1)))
building(w, 4, 3, 10, 9, 4, 'N', 8, wall='red', corner='white', roof='spruce')                      # barn
H_S = [(-34, -12, 6, 6, 3, 'S', -31, 'yellowc', 'white'), (-26, -12, 6, 6, 3, 'S', -23, 'lime', 'white'), (-18, -12, 6, 6, 3, 'S', -15, 'cyan', 'white'), (-10, -12, 6, 6, 3, 'S', -7, 'orange', 'white')]
for (x0, y0, wd, dp, h, fr, dx, wl, cr) in H_S: building(w, x0, y0 - 1, wd, dp, h, fr, dx, wall=wl, corner=cr, roof='spruce', windows=((x0 + 1, 1), (x0 + wd - 2, 1)))
# --- town hall with clock tower
building(w, 8, -31, 18, 10, 5, 'S', 17, wall='sbricks', corner='white', roof='spruce', roof_steps=1)
w.fill(15, -28, 6, 19, -24, 13, 'sbricks'); w.fill(14, -29, 13, 20, -23, 14, 'spruce'); w.fill(15, -28, 14, 19, -24, 16, 'spruce')
for z in range(0, 5): w.blk(12, -20, z, 'white'); w.blk(22, -20, z, 'white')
sign('score', (17, -20.98, 3.7), 8, 2.8, '+y'); sign('clock', (17, -23.98, 10.0), 3.3, 3.3, '+y')
DOORS = {'HALL': make_door('dHALL', 17, -21, 1)}
# --- height-check gazebos
def fountain(cx, cy):
    w.fill(cx - 1, cy - 1, 0, cx + 2, cy + 2, 1, 'sbricks'); w.fill(cx, cy, 0, cx + 1, cy + 1, 1, 'water')
    for (px, py) in ((cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1), (cx + 1, cy + 1)): w.fill(px, py, 1, px + 1, py + 1, 4, 'white')
    w.fill(cx - 1, cy - 1, 4, cx + 2, cy + 2, 5, 'spruce')
fountain(4, -11); fountain(28, -11); fountain(-12, -8)
# --- market stage
w.fill(30, -16, 0, 35, -11, 1, 'smooth')
for (px, py) in ((30, -16), (34, -16), (30, -12), (34, -12)): w.fill(px, py, 1, px + 1, py + 1, 4, 'white')
for i in range(5): w.fill(30 + i, -16, 4, 31 + i, -11, 5, 'red' if i % 2 == 0 else 'white')
# --- cactus
for bx in (16, 19, 22):
    w.fill(bx, -6, 0, bx + 1, -5, 3, 'leaves'); w.fill(bx + 1, -6, 1, bx + 2, -5, 2, 'leaves'); w.fill(bx + 1, -6, 2, bx + 2, -5, 3, 'leaves')
sign('drops', (4.5, -8.93, 4.1), 2.6, 1.7, '+y'); sign('drops', (28.5, -8.93, 4.1), 2.6, 1.7, '+y')
# --- signs on posts
for (x, y) in ((-6, -3.5), (2, -3.5), (22, -3.5), (-20, -3.5), (31, 3)): post_sign('noblink', x, y, '-y')
post_sign('welcome', -35, -3.5, '+x' if False else '-y', 3.2, 2.6)
post_sign('permit', 12, -3.8, '-y', 1.8, 1.8)
# --- lamp posts
for x in range(-30, 44, 8):
    w.box((x - .1, -3.1, 0), (x + .1, -2.9, 3), 'oak_planks'); w.blk(int(x - .5), -4, 3, 'glow') if False else w.box((x - .3, -3.3, 3), (x + .3, -2.7, 3.6), 'glowstone', 0, 'FKRLTB', FULL, 3.0)
# --- wedding arch + flowers
for ax in (21, 25): w.fill(ax, -16, 0, ax + 1, -15, 4, 'wwhite')
w.fill(21, -16, 4, 26, -15, 5, 'wwhite')
for fx in range(21, 26): w.blk(fx, -17, 0, 'pink')
# --- dog (static, staring at a wall) at x -7..-5, y 6.2 area is house wall; place dog near house B wall
def dog(x, y):
    w.box((x - .16, y - .12, 0), (x + .16, y + .12, .2), 'stone'); w.box((x - .15, y - .1, .2), (x - .07, y - .04, .27), 'brown_wool'); w.box((x + .07, y - .1, .2), (x + .15, y - .04, .27), 'brown_wool')
    w.box((x - .1, y - .125, .08), (x - .05, y - .12, .13), 'black_concrete'); w.box((x + .05, y - .125, .08), (x + .1, y - .12, .13), 'black_concrete')
# --- fart-town extras: gas-alarm mat, hay pile, hive, lunch tables, east gate
w.box((-31.9, -1.5, 0), (-29.9, -.4, .06), 'red_wool'); w.box((-29.5, -1.7, 0), (-29.0, -1.2, .55), 'red_wool'); w.box((-29.4, -1.6, .55), (-29.1, -1.3, .7), 'gold_block')
w.fill(-19, 4, 0, -14, 9, 1, 'hay'); w.fill(-18, 5, 1, -15, 8, 2, 'hay'); w.fill(-17, 6, 2, -16, 7, 3, 'hay')
w.box((.6, -9.6, 0), (1.2, -9.0, .5), 'yellow_wool'); w.box((.55, -9.65, .5), (1.25, -8.95, .62), 'brown_wool')
for ty in (-14.3, -11.8):
    w.box((30.4, ty, 1.75), (34.6, ty + .7, 1.85), 'oak_planks')
    for tx in (30.5, 34.3): w.box((tx, ty + .1, 1), (tx + .15, ty + .25, 1.75), 'oak_planks'); w.box((tx, ty + .45, 1), (tx + .15, ty + .6, 1.75), 'oak_planks')
post_sign('permit', -24.5, -3.6, '-y', 1.8, 1.8)
# --- bench
for bx in (-8, 8): w.box((bx, -5.2, .4), (bx + 3, -4.7, .5), 'oak_planks'); w.box((bx + .1, -5.1, 0), (bx + .35, -4.8, .4), 'oak_planks'); w.box((bx + 2.65, -5.1, 0), (bx + 2.9, -4.8, .4), 'oak_planks')
# --- bedroom (for sleeping eyes open)
building(w, 99, -1, 8, 8, 4, 'N', 103, windows=((101, 1), (105, 1)), roof_steps=1)
w.box((101, 3.9, 0), (103, 6.1, .3), 'oak_planks'); w.box((101.05, 4, .3), (102.95, 6, .5), 'white_wool'); w.box((101.2, 5.4, .5), (102.8, 5.95, .62), 'blue_wool'); w.box((101.05, 4.0, .5), (102.95, 4.95, .58), 'red_wool')
w.box((104.2, 5.2, 0), (105.7, 5.9, .9), 'oak_planks')
# --- classroom (open front, white room)
CX0, CX1, CY0, CY1 = 120, 134, 0, 10
w.fill(CX0, CY0, -1, CX1, CY1, 0, 'white', 'T'); w.fill(CX0, CY1 - 1, 0, CX1, CY1, 4, 'wwhite'); w.fill(CX0, CY0, 0, CX0 + 1, CY1, 4, 'wwhite'); w.fill(CX1 - 1, CY0, 0, CX1, CY1, 4, 'wwhite'); w.fill(CX0, CY0, 4, CX1, CY1, 5, 'wwhite'); w.box((CX0 + 1, CY0, 0), (CX1 - 1, CY1 - 1, .04), 'white_concrete', faces='T')
for gx in (123, 130): w.box((gx, 3, 3.9), (gx + 1.2, 4.2, 4.0), 'glowstone', 0, 'FKRLTB', FULL, 3.0)
sign('board', (127, CY1 - 1.02, 2.0), 7, 3, '-y')
for row, yy in enumerate((2.8, 5.0, 7.0)):
    for xx in (122.5, 126.5, 130.5):
        w.box((xx, yy, .75), (xx + 1.5, yy + .9, .85), 'oak_planks'); w.box((xx + .1, yy + .1, 0), (xx + .25, yy + .25, .75), 'oak_planks'); w.box((xx + 1.25, yy + .1, 0), (xx + 1.4, yy + .25, .75), 'oak_planks')
# --- hill with the Statue's pedestal
def hill(cx, cy, R, Hh):
    hts = {}
    for x in range(cx - R, cx + R + 1):
        for y in range(cy - R, cy + R + 1):
            r = math.hypot(x - cx, y - cy)
            if r < R: hts[(x, y)] = int(round(Hh * (1 - r / R) ** 1.3))
    for (x, y), h_ in hts.items():
        if h_ <= 0: continue
        for z in range(0, h_):
            fs = 'T' if z == h_ - 1 else ''
            for k, (dx, dy) in (('R', (-1, 0)), ('L', (1, 0)), ('F', (0, -1)), ('K', (0, 1))):
                if hts.get((x + dx, y + dy), 0) <= z: fs += k
            if fs: w.blk(x, y, z, 'grass' if z >= h_ - 1 else 'dirt', fs)
        w.cells.add((x, y))
    return hts
HILL = (42, 94, 38, 12); hills_h = hill(*HILL)
# --- trees
def tree(x, y, h=4):
    for z in range(h): w.blk(x, y, z, 'log'); w.cells.add((x, y))
    for z in (h - 2, h - 1):
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2: continue
                if (dx, dy) != (0, 0): w.blk(x + dx, y + dy, z, 'leaves')
    for dx in range(-1, 2):
        for dy in range(-1, 2): w.blk(x + dx, y + dy, h, 'leaves')
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): w.blk(x + dx, y + dy, h + 1, 'leaves')
for (x, y) in ((-16, 14), (-2, 16), (12, 15), (22, 14), (33, 16), (-27, 14), (-38, 8), (44, 8), (-4, -22), (-14, -24), (30, -22), (40, -14), (-30, -22), (46, -4), (-44, -6), (6, 24), (-20, 24), (24, 26)): tree(x, y, rnd.choice((4, 5, 6)))
# --- terrain grass top
for x in range(-60, 70):
    for y in range(-60, 70):
        if (x, y) not in w.cells: w.blk(x, y, -1, 'grass', 'T')
for x in range(88, 140):
    for y in range(-14, 16):
        if (x, y) not in w.cells: w.blk(x, y, -1, 'grass', 'T')
# --- tall grass tufts (crossed quads)
tuft_p = os.path.join(TEXD, 'tuft.png')
tim = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); td = ImageDraw.Draw(tim)
for bx_, bh_, bc in ((2, 9, (168, 176, 60)), (5, 13, (190, 196, 80)), (8, 10, (140, 156, 52)), (11, 14, (206, 206, 96)), (13, 8, (160, 170, 64))):
    td.rectangle((bx_, 16 - bh_, bx_ + 1, 15), fill=bc + (255,))
tim.save(tuft_p)
mbt = MB(); trng = random.Random(3)
for _ in range(1300):
    tx_, ty_ = trng.uniform(-40, 50), trng.uniform(-30, 40)
    if -3 < ty_ < 3.2 or (-3 < ty_ < -3 + 0.1): continue
    if (int(math.floor(tx_)), int(math.floor(ty_))) in w.cells: continue
    s_ = trng.uniform(.55, 1.0); a_ = trng.uniform(0, math.pi)
    for ang in (a_, a_ + math.pi / 2):
        dx_, dy_ = math.cos(ang) * s_ / 2, math.sin(ang) * s_ / 2
        mbt.quad([(tx_ - dx_, ty_ - dy_, 0), (tx_ + dx_, ty_ + dy_, 0), (tx_ + dx_, ty_ + dy_, s_), (tx_ - dx_, ty_ - dy_, s_)], [(0, 0), (1, 0), (1, 1), (0, 1)])
tufts = mbt.build('tufts', [tex_mat(tuft_p, True)]); tufts.visible_shadow = False
# --- clouds
for _ in range(14):
    cx, cy, cz = rnd.uniform(-70, 70), rnd.uniform(-60, 110), rnd.uniform(34, 48); sx, sy = rnd.uniform(10, 22), rnd.uniform(6, 12)
    w.flat_box((cx, cy, cz), (cx + sx, cy + sy, cz + 2.2), (.82, .92, .55), 1.0)
# ================= extra assets =================
def stall(x, y, key, items):
    w.box((x, y, 0), (x + 4, y + 1.0, .95), 'oak_planks')
    for px in (x, x + 3.8):
        for py in (y - .1, y + .9): w.box((px, py, 0), (px + .2, py + .2, 2.7), 'oak_log')
    for i in range(8): w.box((x - .2 + .6 * i, y - .6, 2.7), (x + .4 + .6 * i, y + 1.6, 2.9), 'red_wool' if i % 2 == 0 else 'white_wool')
    sign(key, (x + 2, y - .66, 2.1), 3.0, 1.2, '-y'); items(x, y)
def tp_items(x, y):
    cols = ['red_wool', 'blue_wool', 'green_wool', 'yellow_wool', 'orange_concrete', 'cyan_concrete', 'pink_wool']
    for r_ in range(2):
        for i in range(12): w.box((x + .2 + .3 * i, y + .2, .95 + .5 * r_), (x + .46 + .3 * i, y + .6, 1.4 + .5 * r_ - (0 if i % 3 else .08)), cols[(i + r_) % 7])
pl_items = tp_items
stall(30, -5.4, 'stall_tp', tp_items); stall(-8.5, -5.4, 'stall_pl', pl_items)
for bx in range(-30, 40, 4):                                         # flower beds
    if any(abs(bx + 1.2 - dx) < 2.4 for dx in (-29, -21, -9, -1, 19, 27, 37)) or abs(bx + 1) < 4: continue
    w.box((bx, 2.2, 0), (bx + 2.4, 2.9, .3), 'dirt')
    for j in range(6): fx_ = bx + .15 + .38 * j; col = rnd.choice(['red_wool', 'yellow_wool', 'pink_wool', 'white_wool', 'orange_concrete', 'blue_wool', 'lime_wool']); w.box((fx_, 2.35 + .22 * (j % 2), .3), (fx_ + .24, 2.6 + .22 * (j % 2), .66), col)
FLAGC = ['red_wool', 'yellow_wool', 'blue_wool', 'pink_wool', 'lime_wool', 'orange_concrete']
for i, x in enumerate(range(-30, 44, 8)): w.box((x + .1, -3.1, 1.6), (x + .95, -2.9, 2.9), FLAGC[i % 6])
def chicken(x, y):
    w.box((x - .2, y - .12, .35), (x + .2, y + .3, .72), 'white_wool'); w.box((x - .1, y - .22, .6), (x + .1, y - .02, .98), 'white_wool'); w.box((x - .05, y - .32, .72), (x + .05, y - .22, .8), 'orange_concrete'); w.box((x - .03, y - .17, .98), (x + .03, y - .03, 1.08), 'red_wool')
    w.box((x - .12, y, 0), (x - .08, y + .05, .35), 'orange_concrete'); w.box((x + .08, y, 0), (x + .12, y + .05, .35), 'orange_concrete')
def pig(x, y):
    w.box((x - .32, y - .5, .35), (x + .32, y + .5, .95), 'pink_wool'); w.box((x - .28, y - .8, .55), (x + .28, y - .5, 1.05), 'pink_wool'); w.box((x - .13, y - .88, .62), (x + .13, y - .8, .85), 'red_wool')
    for lx in (-.24, .1):
        for ly in (-.4, .3): w.box((x + lx, y + ly, 0), (x + lx + .14, y + ly + .14, .35), 'pink_wool')
for (x, y) in ((26.5, -6.1), (-1.2, -7.4), (33.5, -8.2), (21.5, -4.6)): chicken(x, y)
for (x, y) in ((-5.5, -6.8), (36.5, -6.6), (1.5, -6.9)): pig(x, y)
for (x, y) in ((38, -8), (38, -16), (-1, -17), (36, -21), (-3, -10)): tree(x, y, 4)
for (x, y) in ((-2.4, -4.6), (35.6, -4.6), (14.2, -4.7)): w.box((x - .35, y - .35, 0), (x + .35, y + .35, .9), 'oak_log'); w.box((x - .38, y - .38, .45), (x + .38, y + .38, .55), 'iron_block')   # barrels
for (x, y) in ((16.2, -8.3), (21, -18.2)): w.box((x, y, 0), (x + 1, y + 1, 1), 'hay_block_side'); w.box((x + 1, y, 0), (x + 2, y + 1, 1), 'hay_block_side')
for (x, y) in ((11.5, -2.8), (24, -2.8), (-6, 3.4)): w.box((x - .3, y - .3, 0), (x + .3, y + .3, .7), 'pumpkin_side'); w.box((x - .05, y - .05, .7), (x + .05, y + .05, .85), 'green_wool')
# sewer grate in the square
w.box((13, -14, 0), (16, -12, .06), 'black_concrete')
for i in range(7): w.box((13.15 + .42 * i, -14, .06), (13.3 + .42 * i, -12, .16), 'iron_block')
sign('rope', (4.5, -8.92, .5), 2.2, .7, '+y'); sign('rope', (28.5, -8.92, .5), 2.2, .7, '+y')
def t_nick(d, W, H):
    d.rounded_rectangle((0, 0, W - 1, H - 1), 40, fill=(20, 20, 20)); d.rounded_rectangle((10, 10, W - 11, H - 11), 32, fill=(255, 214, 10)); txt_center(d, W, int(H * .2), 'SHORTY', 110, (20, 20, 20))
def t_gate(d, W, H):
    d.rectangle((0, 0, W, H), fill=(240, 220, 120)); d.rectangle((10, 10, W - 10, H - 10), outline=(60, 40, 20), width=8)
    txt_center(d, W, 30, 'NO WALLS.', 100, (40, 30, 20)); txt_center(d, W, 140, 'NO GUARDS.', 100, (40, 30, 20)); txt_center(d, W, 262, 'ASK THE MAYOR.', 56, (190, 40, 30))
sign_tex('gate', t_gate, 512, 340); post_sign('gate', 37.5, -3.5, '-y', 2.6, 2.4)
sign_tex('nick', t_nick, 512, 160); sign('nick', (131.2, 7.15, 2.8), 1.9, .6, '+y'); sign('nick', (131.2, 7.05, 2.8), 1.9, .6, '-y')
for lx in (130.62, 130.95): w.box((lx, 6.86, 0), (lx + .06, 6.95, 1.0), 'oak_planks')
for lz in (.2, .42, .64, .86): w.box((130.62, 6.88, lz), (131.01, 6.93, lz + .06), 'oak_planks')

w.build()
sm = MB()
for _ in range(170):
    th, ph = rnd.uniform(0, 2 * math.pi), rnd.uniform(math.radians(8), math.radians(80)); R = 140; s_ = rnd.choice((.7, .7, 1.1))
    x, y, z = R * math.cos(ph) * math.cos(th), R * math.cos(ph) * math.sin(th), R * math.sin(ph); add_box(sm, (x, y, z), (x + s_, y + s_, z + s_), FULL)
stars = sm.build('stars', [flat_mat((1, 1, 1), 9.0)])
mm = MB(); add_box(mm, (-20, 110, 52), (-8, 111, 64), FULL); moon = mm.build('moon', [flat_mat((1, 1, .9), 7.0)])
clouds_mat_objs = [o for o in w.static if o.name.startswith('w_flat')]
HATCH = None
# ---------------------------------------------------------------- props
def prop_pool(name, n, boxes, rgb, strength=1.0):
    objs = []
    for i in range(n):
        mb = MB()
        for p0, p1 in boxes: add_box(mb, p0, p1, FULL)
        ob = mb.build(f'{name}{i}', [flat_mat(rgb, strength)]); ob.hide_render = True; objs.append(ob)
    return objs
EXCL = prop_pool('excl', 6, [((-.045, -.045, .2), (.045, .045, .55)), ((-.045, -.045, 0), (.045, .045, .12))], (1, .1, .1), 1.6)
TEARS = prop_pool('tear', 10, [((-.05, -.05, -.05), (.05, .05, .05))], (.35, .65, 1), 1.2)
HAT = prop_pool('hat', 1, [((-.28, -.28, 0), (.28, .28, .12)), ((-.2, -.2, .12), (.2, .2, .55))], (1, 1, 1), 1.0)
DUST = prop_pool('dust', 10, [((-.5, -.5, -.5), (.5, .5, .5))], (.85, .8, .7), 1.0)
mbw = MB(); add_box(mbw, (-2, -19, 0), (36, -4, 1), FULL); WATER = [mbw.build('water', [flat_mat((.12, .42, .95), 0.9)])]; WATER[0].hide_render = True
mbf = MB()
add_box(mbf, (-1.5, -1.5, -14), (1.5, 1.5, -5.2), FULL, midx=1); add_box(mbf, (-1.5, -1.5, -5.2), (1.5, 1.5, 0), FULL, midx=0); add_box(mbf, (-1.52, -1.52, -5.35), (1.52, 1.52, -5.05), FULL, midx=2)
add_box(mbf, (-1.8, -1.8, 0), (1.8, 1.8, 1.4), FULL, midx=0)
for _fx, _fh in ((-1.8, 3.0), (-.83, 3.7), (.14, 3.5), (1.11, 2.8)):
    add_box(mbf, (_fx, -1.4, 1.4), (_fx + .7, 1.4, 1.4 + _fh), FULL, midx=0); add_box(mbf, (_fx - .01, -1.41, 1.4 + _fh * .5), (_fx + .71, 1.41, 1.4 + _fh * .5 + .14), FULL, midx=2); add_box(mbf, (_fx - .01, -1.41, 1.4 + _fh - .3), (_fx + .71, 1.41, 1.4 + _fh), FULL, midx=3)
add_box(mbf, (1.8, -.8, .2), (2.8, .8, 1.7), FULL, midx=0); add_box(mbf, (-1.81, -1.81, 1.2), (1.81, 1.81, 1.4), FULL, midx=2)
FOOT = [mbf.build('foot', [flat_mat((.78, .56, .40), 1.0), flat_mat((.45, .30, .20), 1.0), flat_mat((.60, .40, .28), 1.0), flat_mat((.85, .65, .50), 1.0)])]; FOOT[0].hide_render = True
FLOW = prop_pool('flow', 14, [((-.18, -.18, -.18), (.18, .18, .18))], (1, .45, .75), 1.4)
def poop_mesh():
    mb = MB()
    add_box(mb, (-.5, -.5, 0), (.5, .5, .36), FULL, midx=0); add_box(mb, (-.505, -.505, .0), (.505, .505, .07), FULL, midx=4)
    add_box(mb, (-.37, -.37, .36), (.37, .37, .64), FULL, midx=3); add_box(mb, (-.375, -.375, .36), (.375, .375, .41), FULL, midx=4)
    add_box(mb, (-.23, -.23, .64), (.23, .23, .84), FULL, midx=0); add_box(mb, (-.235, -.235, .64), (.235, .235, .69), FULL, midx=4)
    add_box(mb, (-.1, -.1, .84), (.1, .1, .97), FULL, midx=3); add_box(mb, (-.04, -.04, .97), (.04, .04, 1.04), FULL, midx=0)
    add_box(mb, (-.3, -.4, .06), (-.14, -.3, .3), FULL, midx=3); add_box(mb, (-.45, -.505, .24), (-.3, -.46, .31), FULL, midx=6)  # shine
    for sg in (-1, 1):
        y0, y1 = (-.43, -.37) if sg < 0 else (.37, .43)
        add_box(mb, (-.31, y0, .40), (-.06, y1, .62), FULL, midx=1); add_box(mb, (.06, y0, .40), (.31, y1, .62), FULL, midx=1)
        p0, p1 = (-.44, -.43) if sg < 0 else (.43, .44)
        add_box(mb, (-.22, p0, .43), (-.1, p1, .56), FULL, midx=2); add_box(mb, (.1, p0, .43), (.22, p1, .56), FULL, midx=2)
        m0, m1 = (-.40, -.39) if sg < 0 else (.39, .40)
        add_box(mb, (-.16, m0, .30), (.16, m1, .35), FULL, midx=5)
    return mb.build('poopmesh', [flat_mat((.17, .075, .025), 1.0), flat_mat((1, 1, 1), 1.0), flat_mat((.02, .02, .02), 1.0), flat_mat((.26, .12, .045), 1.0), flat_mat((.09, .04, .012), 1.0), flat_mat((.45, .03, .03), 1.0), flat_mat((.5, .3, .18), 1.0)])
def taco_mesh():
    mb = MB()
    add_box(mb, (-.2, -.08, 0), (.2, .08, .06), FULL, midx=0); add_box(mb, (-.2, -.08, .06), (-.14, .08, .26), FULL, midx=0); add_box(mb, (.14, -.08, .06), (.2, .08, .26), FULL, midx=0)
    add_box(mb, (-.14, -.07, .06), (.14, .07, .15), FULL, midx=2); add_box(mb, (-.14, -.09, .15), (.14, .09, .2), FULL, midx=1); add_box(mb, (-.06, -.1, .17), (.0, .1, .22), FULL, midx=3); add_box(mb, (.05, -.1, .17), (.11, .1, .22), FULL, midx=3)
    return mb.build('tacomesh', [flat_mat((.95, .72, .2), 1.0), flat_mat((.3, .75, .15), 1.0), flat_mat((.45, .22, .1), 1.0), flat_mat((.9, .12, .08), 1.0)])
TACO = []
for _i in range(1): _o = taco_mesh(); _o.hide_render = True; TACO.append(_o)
POOP = []
for _i in range(6): _o = poop_mesh(); _o.hide_render = True; POOP.append(_o)
CASS = prop_pool('cass', 2, [((-.3, -.22, 0), (.3, .22, .1))], (.25, .25, .28)); CASSF = prop_pool('cassf', 2, [((-.26, -.18, 0), (.26, .18, .08))], (.85, .6, .18))
STINK = prop_pool('stink', 16, [((-.1, -.1, -.1), (.1, .1, .1))], (.3, .55, .1), 1.2)
GAS = prop_pool('gas', 24, [((-.22, -.22, -.22), (.22, .22, .22))], (.62, .80, .18), 1.1)
PIN = prop_pool('pin', 40, [((-.045, -.03, -.05), (.045, .03, .05))], (.95, .22, .08), 1.2)
BEE = prop_pool('bee', 10, [((-.04, -.04, -.04), (.04, .04, .04))], (1.0, .8, .1), 1.5)
EXPL = prop_pool('expl', 1, [((-1, -1, -1), (1, 1, 1))], (1.0, .7, .25), 2.6)
BED = prop_pool('bed', 1, [((-.45, -.3, 0), (.45, .3, .2))], (.8, .12, .12), 1.0); BEDP = prop_pool('bedp', 1, [((-.12, -.22, .2), (.12, .22, .3))], (.95, .95, .95), 1.0)
FLY = prop_pool('fly', 8, [((-.035, -.035, -.035), (.035, .035, .035))], (.02, .02, .02), 1.0)
def geyes_mesh():
    mb = MB()
    for ex in (-.62, .12):
        add_box(mb, (ex, -.1, .12), (ex + .5, .1, .56), FULL, midx=0); add_box(mb, (ex + .12, -.17, .15), (ex + .38, -.1, .53), FULL, midx=1); add_box(mb, (ex + .12, .1, .15), (ex + .38, .17, .53), FULL, midx=1)
    return mb.build('geyesmesh', [flat_mat((1.0, .78, .2), 1.6), flat_mat((.02, .02, .02), 1.0)])
GEYES = [geyes_mesh() for _i in range(2)]
for _o in GEYES: _o.hide_render = True

def _mkb(text):
    def f(d, W_, H_):
        d.rounded_rectangle((0, 0, W_ - 1, H_ - 1), 60, fill=(20, 20, 20)); d.rounded_rectangle((12, 12, W_ - 13, H_ - 13), 52, fill=(255, 255, 255)); txt_center(d, W_, int(H_ * .16), text, 120, (20, 20, 20))
    return f
BUBS = {'bPW': 'PEE-YEW!', 'bNN': 'NO! NO! NO!', 'bAL': 'GAS ALARM!', 'bST': 'STAND STILL!', 'bTD': 'TRADITION!', 'bNT': 'SMELLS LIKE NOTHING', 'bGG': '*GAG*', 'bSH': 'SHHH...', 'bDT': '...', 'bWO': 'WOAH!', 'bHM': 'HMMM'}
PROPS_B = {}
for _k, _t in BUBS.items():
    sign_tex(_k, _mkb(_t), 512, 200); _pool = []
    for _i in range(10):
        _o = sign(_k, (0, 0, 0), 1.5, .6, '-y'); _o.hide_render = True; _pool.append(_o)
    PROPS_B[_k] = _pool
BUB_LINE = {}
BUB_NOMILO = {'school'}
PROPS = {**PROPS_B, 'taco': TACO, 'poop': POOP, 'stink': STINK, 'fly': FLY, 'geyes': GEYES, 'excl': EXCL, 'tear': TEARS, 'hat': HAT, 'dust': DUST, 'water': WATER, 'foot': FOOT, 'flow': FLOW, 'cass': CASS, 'cassf': CASSF, 'gas': GAS, 'pin': PIN, 'bee': BEE, 'expl': EXPL, 'bed': BED, 'bedp': BEDP}

# ---------------------------------------------------------------- cast
ROSTER = {r['name'].lower(): r for r in json.load(open(os.path.join(HERE, 'roster.json')))}; ROSTER['zombie']['file'] = 'zombie_fix.png'; ROSTER['creeper'] = dict(name='Creeper', file='creeper_skin.png', slim=False); ROSTER['ashen']['file'] = 'ashen_lit.png'
CAST = {'milo': ('ashen', 1.0), 'nora': ('nora', 1.0), 'hank': ('hank', 1.0), 'gus': ('gus', 1.0), 'marge': ('marge', 1.0), 'dot': ('dot', 0.8), 'mayor': ('mayor pea', 1.0),
        'giant': ('grandpa wick', 15.0), 'kofi': ('kofi', 1.0), 'piper': ('piper', 1.0), 'biff': ('biff', 1.0), 'juno': ('juno', 1.0), 'wren': ('wren', 1.0),
        'finn': ('finn', 1.0), 'otis': ('otis', 1.0), 'skye': ('skye', 1.0), 'ziggy': ('ziggy', 1.0), 'pip': ('pip', 0.9), 'dash': ('dash', 1.0), 'bo': ('bo', 0.85),
        'lila': ('lila', 1.0), 'rocco': ('rocco', 1.0), 'sage': ('sage', 1.0), 'tilly': ('tilly', 1.0), 'bram': ('bram', 1.0), 'cleo': ('cleo', 1.0), 'ivy': ('ivy', 1.0), 'pablo': ('pablo', 1.0), 'mabel': ('mabel', 1.0), 'zombie': ('zombie', 1.0), 'creeper': ('creeper', 1.0), 'zombie2': ('zombie', 1.0), 'zombie3': ('zombie', 1.0), 'zombie4': ('zombie', 1.0), 'zombie5': ('zombie', 1.0), 'zombie6': ('zombie', 1.0), 'zombie7': ('zombie', 1.0), 'zombie8': ('zombie', 1.0)}
chars = {k: Char(k, ROSTER[v[0]]['file'], ROSTER[v[0]]['slim'], v[1]) for k, v in CAST.items()}
NPCS = ['nora', 'hank', 'gus', 'marge', 'kofi', 'piper', 'biff', 'juno', 'wren', 'finn', 'otis', 'skye', 'ziggy', 'dash', 'lila', 'rocco', 'sage', 'tilly', 'bram', 'cleo', 'ivy', 'pablo']
cam_d = bpy.data.cameras.new('cam'); cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36; cam_d.clip_end = 900; cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam); sc.camera = cam
DOF = os.environ.get('DOF', '0') == '1'
if DOF: cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = float(os.environ.get('FSTOP', 4.0))

# ---------------------------------------------------------------- animation library
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(max(0.0, min(1.0, x)))
S = lambda lt, f, a=1.0, ph=0.0: a * math.sin(lt * f + ph)
def anim(kind, lt, p):
    P = {}; fwd = 0.0; dz = 0.0; sh = 0.0; ph = p.get('ph', 0.0)
    if kind in ('idle', 'stare'):
        P['upper'] = (S(lt, 2.2, 1.0, ph), 0, 0); P['armR'] = (S(lt, 2.2, 2, ph), 0, 0); P['armL'] = (-S(lt, 2.2, 2, ph), 0, 0); P['head'] = (0, 0, S(lt, 1.1, 2.5, ph))
    elif kind in ('walk', 'run'):
        run = kind == 'run'; sp = p.get('speed', 4.2 if run else 1.6); L_ = .75
        om = max(1.9 * sp, 8.0) if run else max(3.4 * sp, 5.0)
        A_ = min(max(sp / (L_ * om) * 1.15, .14), .95 if run else .62); th = lt * om; s = math.sin(th); ad = math.degrees(A_)
        lag = .35 if run else .55; arm = ad * (1.15 if run else .8)
        P['legR'] = (ad * s, 0, 0); P['legL'] = (-ad * s, 0, 0)
        P['armR'] = (-arm * math.sin(th - lag), 0, 0); P['armL'] = (arm * math.sin(th - lag), 0, 0)
        P['upper'] = ((8 + 5 * min(1, sp / 4.2)) if run else 3, 0, 4 * s * (1.6 if run else 1.0)); P['head'] = (0, 0, -3 * s)
        fwd = sp * lt; dz = -L_ * (1 - math.cos(A_ * s)) + (.10 if run else .03) * (1 - abs(s))
    elif kind == 'wave':
        P['armR'] = (0, 155 + S(lt, p.get('wf', 11), 22, ph), 0); P['head'] = (0, 0, S(lt, 2, 5)); P['upper'] = (S(lt, 2.2, 1.2), 0, 0)
    elif kind == 'wave2':
        P['armR'] = (0, 155 + S(lt, 11, 22, ph), 0); P['armL'] = (0, -(155 + S(lt, 11, 22, ph + 1.4)), 0); P['head'] = (0, 0, S(lt, 3, 6)); dz = .08 * abs(math.sin(lt * 7 + ph))
    elif kind == 'faint':
        t0 = p.get('t0', .35); a = ease((lt - t0) / .45)
        P['rootrot'] = (-90 * a, 0, 0); dz = 0.12 * a; P['armR'] = (0, 60 * a, 0); P['armL'] = (0, -60 * a, 0)
    elif kind == 'gasp':
        k = ease(lt / .15); P['armR'] = (0, k * (125 + S(lt, 18, 6)), 0); P['armL'] = (0, -k * (125 + S(lt, 18, 6, 1)), 0); P['head'] = (-14 * k, 0, 0); dz = .06 * abs(math.sin(min(lt, .4) * 8))
    elif kind == 'point':
        P['armR'] = (-92, 0, 0); P['head'] = (0, 0, S(lt, 6, 4)); P['upper'] = (S(lt, 2.2, 1.2), 0, 0)
    elif kind == 'panic':
        P['armR'] = (0, 150 + S(lt, 22, 12), 0); P['armL'] = (0, -(150 + S(lt, 22, 12, 1)), 0); P['head'] = (0, 0, S(lt, 25, 8)); sh = 0.02 * math.sin(lt * 40); dz = .06 * abs(math.sin(lt * 14 + ph))
    elif kind == 'cry':
        P['armR'] = (-125 + S(lt, 9, 6), 0, 0); P['armL'] = (-125 + S(lt, 9, 6, 1), 0, 0); P['head'] = (22, 0, S(lt, 14, 4)); P['upper'] = (8, 0, 0); sh = 0.012 * math.sin(lt * 30)
    elif kind == 'sit':
        P['legR'] = (-90, 0, 0); P['legL'] = (-90, 0, 0); P['armR'] = (-35 + S(lt, 2, 2), 0, 0); P['armL'] = (-35, 0, 0); dz = p.get('sdz', -0.20)
    elif kind == 'lie':
        P['rootrot'] = (-90, 0, 0); dz = p.get('dz', .12); P['upper'] = (S(lt, 2, 1.5), 0, 0)
    elif kind == 'rub':
        P['armR'] = (-150 + S(lt, 14, 8), 0, 0); P['head'] = (6, 0, S(lt, 9, 5)); P['upper'] = (S(lt, 2.2, 1.0), 0, 0)
    elif kind == 'drop':
        k = ease(lt / .3); P['head'] = (-32 * k, 0, 0); P['armR'] = (-135 * k, 0, 0); P['upper'] = (-5 * k, 0, 0)
    elif kind == 'sneeze':
        a = ease(lt / .5); b = ease((lt - .5) / .12); P['head'] = (-24 * a + 60 * b * (1 - ease((lt - .75) / .3)), 0, 0); P['upper'] = (-8 * a + 30 * b * (1 - ease((lt - .75) / .3)), 0, 0); P['armR'] = (-130 * a, 0, 0)
    elif kind == 'shake':
        P['head'] = (0, S(lt, 14, 5), S(lt, 12, 25)); P['armR'] = (3, 0, 0); P['armL'] = (-3, 0, 0)
    elif kind == 'jump':
        dz = .35 * abs(math.sin(lt * 7 + ph)); P['armR'] = (0, 140, 0); P['armL'] = (0, -140, 0)
    elif kind == 'cover':          # giant shy: hands at face, shoulders tremble
        P['armR'] = (-122 + S(lt, 3, 3), 0, 0); P['armL'] = (-122 + S(lt, 3, 3, 1), 0, 0); P['head'] = (24 + S(lt, 2, 2), 0, 0); P['upper'] = (6, 0, 0)
    elif kind == 'gcry':
        P['armR'] = (-122 + S(lt, 9, 4), 0, 0); P['armL'] = (-122 + S(lt, 9, 4, 1), 0, 0); P['head'] = (24 + S(lt, 9, 3), 0, 0); P['upper'] = (6 + S(lt, 9, 2), 0, 0); sh = .08 * math.sin(lt * 9)
    elif kind == 'peek':           # hands lower, face shows
        k = ease(lt / p.get('dur', 1.0)); P['armR'] = (-122 + 70 * k, 0, 0); P['armL'] = (-122 + 70 * k, 0, 0); P['head'] = (24 - 24 * k, 0, 0)
    elif kind == 'gwalk':
        s = math.sin(lt * p.get('f', 2.6)); P['legR'] = (26 * s, 0, 0); P['legL'] = (-26 * s, 0, 0); P['armR'] = (-14 * s, 0, 0); P['armL'] = (14 * s, 0, 0); dz = .25 * abs(s)
    elif kind == 'greach':
        k = ease(lt / .6); P['armR'] = (-85 * k, 0, 0); P['armL'] = (-10, 0, 0); P['head'] = (-6, 0, 0)
    elif kind == 'gwave':
        P['armR'] = (0, 150 + S(lt, 4, 18), 0); P['armL'] = (-8, 0, 0); P['head'] = (0, 0, S(lt, 2, 6))
    elif kind == 'gcrouch':
        P['legR'] = (-50, 0, 0); P['legL'] = (-50, 0, 0); P['armR'] = (-75, 0, 0); P['armL'] = (-15, 0, 0); P['upper'] = (25, 0, 0); P['head'] = (-10, 0, 0); dz = -.40 * 14 * .0586 * 1.4

    elif kind == 'coat':
        P['upper'] = (26 + S(lt, 6, 3, ph), 0, S(lt, 3, 2, ph)); P['armR'] = (0, 50 + S(lt, 5, 6, ph), 0); P['armL'] = (0, -(50 + S(lt, 5, 6, ph + 1)), 0); P['head'] = (-14, 0, 0); sh = .01 * math.sin(lt * 30)
    elif kind == 'sway':
        P['upper'] = (S(lt, 1.6, 1.4, ph), 0, S(lt, 1.1, 5, ph)); P['armR'] = (S(lt, 1.6, 4, ph), 0, 0); P['armL'] = (-S(lt, 1.6, 4, ph), 0, 0); P['head'] = (S(lt, 1.3, 3, ph), 0, S(lt, .9, 14, ph)); dz = .015 * abs(math.sin(lt * 1.6 + ph))
    elif kind == 'stoic':
        P['upper'] = (S(lt, 2.0, .6, ph), 0, 0); P['head'] = (0, 0, S(lt, .7, 2, ph)); P['armR'] = (S(lt, 2.0, 1, ph), 0, 0); P['armL'] = (-S(lt, 2.0, 1, ph), 0, 0)
    elif kind == 'pinch':
        P['armR'] = (-150 + S(lt, 9, 5, ph), 0, 0); P['head'] = (6, 0, S(lt, .9, 7, ph)); P['upper'] = (S(lt, 1.8, 1.4, ph), 0, S(lt, 1.2, 4, ph)); P['armL'] = (-S(lt, 1.8, 3, ph), 0, 0)
    elif kind == 'sniff':
        P['upper'] = (14 + S(lt, 9, 5, ph), 0, 0); P['head'] = (10 + S(lt, 12, 7, ph), 0, S(lt, 1.4, 6, ph)); P['armR'] = (S(lt, 2, 3, ph), 0, 0); P['armL'] = (-S(lt, 2, 3, ph), 0, 0)
    elif kind == 'gag':
        P['head'] = (-18 + S(lt, 22, 6, ph), 0, S(lt, 14, 6, ph)); P['armR'] = (-150, 0, 0); P['upper'] = (14 + S(lt, 20, 4, ph), 0, 0); sh = .012 * math.sin(lt * 40 + ph)
    elif kind == 'hug':
        P['armR'] = (-82 + S(lt, 6, 3), 0, 0); P['armL'] = (-82 + S(lt, 6, 3, 1), 0, 0); P['upper'] = (8 + S(lt, 6, 2), 0, 0); P['head'] = (0, 0, S(lt, 1.5, 4)); dz = .03 * abs(math.sin(lt * 6))
    elif kind == 'zwalk':
        s = math.sin(lt * 5.0 + ph); sp = p.get('speed', 1.1); P['legR'] = (26 * s, 0, 0); P['legL'] = (-26 * s, 0, 0); P['armR'] = (-88 + S(lt, 5, 5, ph + 1), 0, 0); P['armL'] = (-88 - S(lt, 5, 5, ph + 1), 0, 0); P['upper'] = (4, 0, 3 * s); P['head'] = (0, 0, S(lt, 2.5, 6, ph)); fwd = sp * lt; dz = .04 * abs(s)
    elif kind == 'wrise':
        k_ = ease(lt / 1.0); dz = -1.5 * (1 - k_); P['armR'] = (0, 150 * k_, 0); P['armL'] = (0, -150 * k_, 0); P['head'] = (0, 0, S(lt, 3, 5))
    elif kind == 'gsit':
        P['legR'] = (-90, 0, 0); P['legL'] = (-90, 0, 0); P['armR'] = (-122 + S(lt, 3, 3), 0, 0); P['armL'] = (-122 + S(lt, 3, 3, 1), 0, 0); P['head'] = (24 + S(lt, 2, 2), 0, 0); P['upper'] = (6, 0, 0); dz = -9.3
    elif kind == 'gup':
        k = ease(lt / p.get('dur', 1.2)); P['legR'] = (-90 * (1 - k), 0, 0); P['legL'] = (-90 * (1 - k), 0, 0); P['armR'] = (-122 * (1 - k) - 10 * k, 0, 0); P['armL'] = (-122 * (1 - k) - 10 * k, 0, 0); P['head'] = (24 * (1 - k), 0, 0); dz = -9.3 * (1 - k); sh = .07 * math.sin(lt * 25) * (1 - k)
    elif kind == 'hold':
        P['upper'] = (14, 0, 0); P['legR'] = (-12 + S(lt, 9, 6, ph), 0, 0); P['legL'] = (14 + S(lt, 9, 6, ph + 1.6), 0, 0); P['armR'] = (-30, 0, 0); P['armL'] = (-30, 0, 0); sh = .012 * math.sin(lt * 31 + ph); dz = .05 * abs(math.sin(lt * 9 + ph))
    elif kind == 'hwalk':
        s_ = math.sin(lt * 5); P['upper'] = (12, 0, 0); P['legR'] = (14 * s_, 0, 0); P['legL'] = (-14 * s_, 0, 0); P['armR'] = (-28, 0, 0); P['armL'] = (-28, 0, 0); fwd = p.get('speed', .9) * lt; sh = .01 * math.sin(lt * 31); dz = .04 * abs(s_)
    elif kind == 'push':
        P['armR'] = (-85, 0, 0); P['armL'] = (-85, 0, 0); P['upper'] = (18 + S(lt, 8, 5, ph), 0, 0); P['legR'] = (-18, 0, 0); P['legL'] = (16, 0, 0); fwd = .06 * math.sin(lt * 8 + ph)
    elif kind == 'sink':
        dz = -2.6 * ease(lt / .9); P['armR'] = (0, 150 + S(lt, 22, 12), 0); P['armL'] = (0, -(150 + S(lt, 22, 12, 1)), 0); sh = .015 * math.sin(lt * 35)
    elif kind == 'grise':
        k = ease(lt / p.get('dur', 2.2)); dz = -27.0 * (1 - k); P['armR'] = (-8, 0, 0); P['armL'] = (-8, 0, 0); P['head'] = (0, 0, S(lt, 2, 3)); sh = .09 * math.sin(lt * 20) * (1 - k)
    elif kind == 'gbelly':
        P['armR'] = (-48 + S(lt, 8, 4), 0, 0); P['armL'] = (-48 + S(lt, 8, 4, 1), 0, 0); P['upper'] = (16, 0, 0); P['head'] = (14, 0, 0); P['legR'] = (-8, 0, 0); P['legL'] = (8, 0, 0); sh = .07 * math.sin(lt * 14)
    return P, fwd, dz, sh
# ---------------------------------------------------------------- shot table
import fart_script as blink_script
SHOTS = []
hz = lambda x, y: (lambda r: int(round(HILL[3] * (1 - r / HILL[2]) ** 1.3)) if r < HILL[2] else 0)(math.hypot(x - HILL[0], y - HILL[1]))
def K(p, l, f=28, kind='in', amt=None, shake=0.0, at=None):
    p = Vector(p); l = Vector(l); d = l - p; push = Vector((0, 0, 0)); lp = Vector((0, 0, 0))
    if kind == 'in': push = d * (amt if amt is not None else .08)
    elif kind == 'out': push = -d * (amt if amt is not None else .06)
    elif kind == 'pan': side = Vector((-d.y, d.x, 0)).normalized(); lp = side * (amt if amt is not None else .8); push = d * .03
    elif kind == 'rise': push = Vector((0, 0, amt if amt is not None else 1.2)); lp = Vector((0, 0, (amt if amt is not None else 1.2) * .5))
    return dict(p=tuple(p), l=tuple(l), f=f, push=tuple(push), lpush=tuple(lp), shake=shake, at=at)
def A(key, x, y, yaw=0, kind='idle', z=0, **prm): return (key, (x, y, z), yaw, kind, prm)
def shot(line, cams, actors, fx=None, night=False): SHOTS.append(dict(line=line, cams=cams, actors=actors, fx=fx, night=night))
def Z(i): return 'zombie' if i == 0 else 'zombie%d' % (i + 1)
SHOTS_PLACEHOLDER = None
GIANT = (9, -15)
def G(kind, cam=None, x=GIANT[0], y=GIANT[1], yaw=180, **prm):
    d = dict(prm)
    if cam is not None: d['cam'] = cam
    return A('giant', x, y, yaw, kind, **d)
def YW(ax, ay, tx, ty): return math.degrees(math.atan2(tx - ax, -(ty - ay)))
def sv(t0, a, b, d=.55): return [(0, a), (t0, a), (t0 + d, b)]
def poof(x, y, ct, t0, r=.35, z0=.1, off=0):
    d = ct - t0
    return [] if (d < 0 or d > .9) else [('dust', off + i, (x + math.cos(i * 1.05) * (r + 1.3 * d), y + math.sin(i * 1.05) * (r + 1.3 * d), z0 + .5 * d), 1, .2 + .5 * d) for i in range(6)]
def pop(txt, x, y, z, ct, t0, s=1.0, dur=1.5, rise=.6):
    d = ct - t0
    return [] if (d < 0 or d > dur) else [(txt, 0, (x, y, z + rise * ease(d / dur)), 1, s)]
def ring(cx, cy, r, keys, a0=0, kind='stare', faces=None, sc=1.0, **kw):
    out = []
    for i, k in enumerate(keys):
        a = a0 + 2 * math.pi * i / len(keys); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        out.append(A(k, x, y, YW(x, y, cx, cy), kind, faces=faces, sc=sc, ph=i * .8, **kw))
    return out
def crowd(pts, keys, yaw, kind='stare', face='wide', scl=None, **kw):
    return [A(k, x, y, yaw if not callable(yaw) else yaw(x, y), kind, face=face, sc=(scl[i % len(scl)] if scl else 1.0), ph=i * .9, **kw) for i, ((x, y), k) in enumerate(zip(pts, keys))]
def armfx(cx, cy, z): return [('foot', 0, (cx, cy, z), 1, 1)]
def dustfx(cx, cy, ct, n=10, r=2.0):
    return [('dust', i, (cx + math.cos(i * .63) * (r + 2.4 * ct), cy + math.sin(i * .63) * (r + 2.4 * ct), .5 + .9 * ct), 1, .5 + ct * 1.1) for i in range(n)]
def eyesfx(ct, x=14.5, y=-13.0): return [('geyes', 0, (x, y, .10), 1, 1.7 + .08 * math.sin(ct * 6))]
SZ = [1.0, .7, .45, .85, .3, .6, 1.0, .5, .75, .38]


# ================= MAYOR-FARTS SHORT: shots (each phrase = one camera) =================
def gas(x, y, z, ct, t0, dx=-1, n=8, life=1.9, spd=1.0):
    d = ct - t0
    if d < 0 or d > life: return []
    return [('gas', i, (x + dx * (.2 + spd * d * (.55 + .22 * i)), y + .26 * math.sin(i * 2.3 + d * 3), z + .1 * (i % 3) + .22 * d), 1, .35 + .75 * d * (1 - .25 * i / n)) for i in range(n)]
def PN(lst, off=0, ks=None):
    """clothespin on each (x, y, yaw[, sc]) nose"""
    def f(lt, dur, k, ct):
        if ks is not None and k not in ks: return []
        out = []
        for i, a in enumerate(lst):
            x, y, yw = a[0], a[1], a[2]; s_ = a[3] if len(a) > 3 else 1.0
            out.append(('pin', off + i, (x + math.sin(D(yw)) * .30 * s_, y - math.cos(D(yw)) * .30 * s_, 1.50 * s_), 1, 1.0))
        return out
    return f
def FXS(*fs):
    return lambda lt, dur, k, ct: sum([f(lt, dur, k, ct) for f in fs], [])
def ONLY(kk, f):
    return lambda lt, dur, k, ct: f(lt, dur, k, ct) if k == kk else []
def line_ps(x0, y0, n, dx, yaw, keys, **kw):
    return [(keys[i % len(keys)], x0 + dx * i, y0 + .35 * math.sin(i * 1.7), yaw) for i in range(n)]
def npcs(pos, face='wide', kind='sway', **kw):
    return [A(k, x, y, yw, kind, face=face, ph=i * .9, **kw) for i, (k, x, y, yw) in enumerate(pos)]
def bees(cx, cy, cz, ct, n=8, r=.9):
    return [('bee', i, (cx + r * math.cos(ct * (2.5 + .3 * i) + i), cy + r * math.sin(ct * (2.2 + .25 * i) + i * 1.3), cz + .35 * math.sin(ct * 3 + i)), 1, 1.8) for i in range(n)]
N = NPCS


def arc(cx, cy, r, n, a0, a1, keys):
    out = []
    for j in range(n):
        a = math.radians(a0 + (a1 - a0) * j / max(1, n - 1)); x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        out.append((keys[j % len(keys)], x, y, YW(x, y, cx, cy)))
    return out
def PNL(lst): return [(x, y, yw) for (_, x, y, yw) in lst]
def bedfx(x0, y0, sp, k_on):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        x = x0 + sp * ct
        return [('bed', 0, (x + .55, y0, 1.05), 1, 1.0), ('bedp', 0, (x + .55 - .28, y0, 1.18), 1, 1.0)]
    return f
def boom(x, y, z, ct, t0):
    d = ct - t0
    if d < 0 or d > 1.2: return []
    return [('expl', 0, (x, y, z + 1.0 * d), 1, .3 + 1.4 * ease(d / .5) * (1 - .4 * ease((d - .5) / .7)))] + [('dust', i, (x + math.cos(i * .63) * (.8 + 2.4 * d), y + math.sin(i * .63) * (.8 + 2.4 * d), 1 + 1.0 * d), 1, .5 + d) for i in range(10)]
def cloudx(k_on, x0, x1, y, n, big=1.1):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        return [('gas', i, (x0 + (x1 - x0) * i / max(1, n - 1), y + .35 * math.sin(i * 2.1 + ct), .8 + .34 * (i % 3) + .06 * math.sin(ct * 4 + i)), 1, big * (.8 + .22 * ((i * 5) % 3)) + .05 * math.sin(ct * 3 + i)) for i in range(n)]
    return f
def cloud(k_on, x0, x1, y0, y1, n, ct_s=3.0, big=1.4):
    def f(lt, dur, k, ct):
        if k != k_on: return []
        return [('gas', i, (x0 + (x1 - x0) * ((i * 7) % n) / n + .12 * math.sin(ct * 2 + i), y0 + (y1 - y0) * i / max(1, n - 1), .9 + .28 * (i % 4) + .06 * math.sin(ct * 4 + i)), 1, big + .1 * math.sin(ct * ct_s + i)) for i in range(n)]
    return f

# ---- hook
_h = line_ps(-30.5, -.7, 6, 1.3, 0, N[2:9])
shot('hook', [K((-27.6, -3.3, 1.3), (-27.6, -.7, 1.45), 30, 'in', .05), K((-27.3, -3.3, 1.2), (-27.3, -.3, 1.25), 30, 'in', .05), K((-28.2, -2.2, 1.7), (-27.9, -.3, 1.65), 40, 'in', .06)],
     npcs(_h, 'wide', 'sway', cam=0) + [A('sage', -27.9, -.3, 90, 'stoic', cam=1, face='wide'), A('mayor', -26.6, -.3, 90, 'coat', cam=1, face='grin'),
      A('sage', -27.9, -.3, 90, 'stoic', cam=2, faces=[(0, 'wide'), (.6, 'red')], bub='bPW', bt=(.5, 1.6), bz=2.1)],
     fx=FXS(PN(PNL(_h), 0, (0,)), ONLY(1, lambda lt, dur, k, ct: gas(-27.2, -.3, 1.0, ct, .65, -1, 8, 1.3)), ONLY(2, lambda lt, dur, k, ct: gas(-27.3, -.3, 1.0, ct + .3, .0, -1, 8, 1.8) + PN([(-27.9, -.3, 90)], 0)(lt, dur, k, ct))))
# ---- g1 clothespins
_g1 = [('kofi', -20.4, 1.3, 0), ('piper', -19.2, 1.2, 0), ('biff', -18.0, 1.3, 0)]
shot('g1', [K((-19.2, -.9, 1.5), (-19.2, 1.3, 1.45), 28, 'in', .05), K((-19.3, .1, 1.66), (-19.2, 1.2, 1.62), 40, 'in', .05)],
     npcs(_g1, 'smile', 'sway', cam=0) + [A('piper', -19.2, 1.2, 0, 'pinch', cam=1, faces=[(0, 'flat'), (.5, 'red')])],
     fx=FXS(PN(PNL(_g1), 0, (0,)), PN([(-19.2, 1.2, 0)], 0, (1,))))
# ---- g2 gas-alarm mat
shot('g2', [K((-31.6, -3.2, 1.0), (-31.2, -.5, .55), 28, 'in', .05), K((-31.6, -3.8, 1.5), (-30.6, -.6, 1.35), 34, 'in', .05)],
     [A('gus', -30.7, -1.0, 0, 'sway', cam=1, face='wide', bub='bAL', bt=(.4, 1.6), bz=2.1)],
     fx=ONLY(1, lambda lt, dur, k, ct: PN([(-30.7, -1.0, 0)], 0)(lt, dur, k, ct) + ([('flow', i, (-29.25, -1.45, .8 + .22 * i), 1, .5) for i in range(2)] if ct > .4 else [])))
# ---- g3 no walls, no guards, no zombie
_cheer = [('nora', 14.4, -18.2, 180), ('hank', 15.8, -18.0, 180), ('gus', 17.2, -18.3, 180), ('marge', 18.6, -18.0, 180), ('dot', 20.0, -18.2, 180)]
shot('g3', [K((37.6, .6, 1.8), (37.5, -3.5, 2.1), 28, 'in', .05), K((17.0, -13.0, 3.0), (17.0, -20.9, 3.6), 30, 'in', .06), K((17.2, -13.4, 1.5), (17.2, -18.4, 1.7), 30, 'in', .05)],
     [A('mayor', 17, -19.4, 180, 'wave', cam=1, face='grin')] + [A(k, x, y, yw, 'wave2', cam=2, face='smile', ph=i) for i, (k, x, y, yw) in enumerate(_cheer)],
     fx=PN(PNL(_cheer), 0, (2,)))
# ---- rule : law at the hall, far arc of nose-pinchers around the hero
_ring = arc(12.5, -11.4, 2.7, 8, 15, 165, N)
shot('rule', [K((17.0, -15.0, 1.3), (17.0, -20.4, 1.9), 28, 'in', .05), K((12.4, -8.2, 1.0), (12.5, -11.4, 1.5), 28, 'in', .06)],
     [A('mayor', 17, -19.8, 180, 'point', cam=0, face='grin')] + [A(k, x, y, yw, 'pinch', cam=1, faces=[(0, 'scared'), (.7, 'red')], ph=i) for i, (k, x, y, yw) in enumerate(_ring)] + [A('milo', 12.5, -11.4, 180, 'stoic', cam=1), A('mayor', 13.9, -10.0, 180, 'coat', cam=1, face='grin')],
     fx=PN(PNL(_ring), 0, (1,)))
# ---- arr : hero walks in with bed, then the welcome sign
shot('arr', [K((-26.4, -3.3, 1.2), (-30.8, -.4, 1.2), 30, 'in', .04), K((-35.0, -8.6, 2.3), (-35.0, -3.6, 2.5), 26, 'in', .05)],
     [A('milo', -31.8, -.4, 90, 'hwalk', cam=0, speed=1.2)] + [A('nora', -30.0, 1.4, 0, 'sway', cam=0, face='wide')] + [A('milo', -37.8, -5.3, 90, 'walk', cam=1, speed=1.2)],
     fx=FXS(bedfx(-31.8, -.4, 1.2, 0), PN([(-30.0, 1.4, 0)], 0, (0,))))
# ---- brk : coat, run
shot('brk', [K((-27.4, -3.3, 1.2), (-27.6, -.2, 1.3), 28, 'in', .05), K((-22.3, -3.2, .85), (-27.4, -.2, 1.1), 40, 'in', .05, shake=.04)],
     [A('mayor', -26.9, -.2, 90, 'coat', cam=0, face='grin'), A('milo', -28.3, -.2, 90, 'stoic', cam=0), A('milo', -30.0, -.2, 90, 'run', cam=1, speed=4.2), A('mayor', -26.0, -.2, 90, 'coat', cam=1, face='grin')],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: gas(-27.5, -.2, 1.0, ct, .85, -1, 8, 1.2)), ONLY(1, lambda lt, dur, k, ct: gas(-26.6, -.2, 1.0, ct + .3, .0, -1, 8, 1.6))))
# ---- chase : bakery stall (x 30-34), barrel (35.6,-4.6)
shot('chase', [K((24.5, -9.0, 1.3), (29.5, -7.0, 1.2), 28, 'in', .05), K((35.6, -8.6, 1.5), (35.6, -4.6, 1.0), 28, 'in', .06), K((31.4, -8.0, 1.3), (34.6, -4.6, 1.1), 36, 'in', .05)],
     [A('milo', 24.5, -7.2, 90, 'run', cam=0, speed=3.6), A('mayor', 22.6, -7.2, 90, 'run', cam=0, face='grin'), A('kofi', 31.6, -6.2, 180, 'gasp', cam=0, face='scared')] +
     [A('milo', 35.6, -4.6, 0, 'idle', z=-.55, cam=1), A('mayor', 33.4, -4.6, 270, 'coat', cam=2, face='grin'), A('milo', 35.6, -4.6, 0, 'idle', z=-.55, cam=2, bub='bNN', bt=(.7, 2.0), bz=2.3)],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: [('fly', i, (31.0 + .5 * math.cos(ct * 6 + i), -5.6 + .4 * math.sin(ct * 5 + i), 1.5 + .2 * i), 1, 1.0) for i in range(5)]), ONLY(2, lambda lt, dur, k, ct: gas(33.9, -4.6, .95, ct, .45, 1, 8, 1.4))))
# ---- lunch : everyone moves away
_t1 = [(N[i], 30.9 + .85 * i, -14.65, 180) for i in range(4)] + [(N[4 + i], 30.9 + .85 * i, -13.25, 0) for i in range(4)]
shot('lunch', [K((32.5, -7.2, 2.2), (32.5, -13.5, 1.5), 26, 'in', .04), K((34.8, -8.4, 2.6), (32.4, -12.2, 1.6), 40, 'in', .05)],
     [A(k, x, y, yw, 'sit', z=1.0, cam=0, face='smile', ph=i) for i, (k, x, y, yw) in enumerate(_t1)] + [A('milo', 34.1, -11.0, 180, 'sit', z=1.0, cam=0)] +
     [A(k, x, y, yw, 'walk', z=1.0, cam=1, speed=1.8, face='flat', ph=i) for i, (k, x, y, yw) in enumerate([('kofi', 31.6, -11.6, 270), ('piper', 33.0, -11.9, 270), ('biff', 34.5, -11.5, 270)])] + [A('milo', 32.4, -12.4, 180, 'sit', z=1.0, cam=1, bub='bPW', bt=(.9, 2.2), bz=1.9)],
     fx=PN(PNL(_t1), 0, (0,)))
# ---- night : hay pile + groan  (night)
shot('night', [K((-12.6, .5, 1.2), (-16.0, 5.6, 1.9), 30, 'in', .05), K((-12.6, 1.8, 3.4), (-16.5, 5.2, 2.5), 34, 'in', .06, shake=.03)],
     [A('milo', -16.5, 5.2, 90, 'lie', z=2.3, dz=0, cam=0), A('milo', -16.5, 5.2, 90, 'lie', z=2.3, dz=0, cam=1)], night=True,
     fx=lambda lt, dur, k, ct: [('geyes', 0, (-21.0, 1.4, .7), 1, 1.6 + .1 * math.sin(ct * 6))] if k == 1 else [])
# ---- clue : zombie
shot('clue', [K((-9.3, -.9, 1.6), (-9.0, .4, 1.6), 38, 'in', .06), K((-14.0, -1.6, 1.4), (-10.5, .4, 1.2), 28, 'in', .05)],
     [A('zombie', -9.0, .4, 0, 'idle', cam=0, face='wide'), A('zombie', -10.8, .4, 270, 'zwalk', cam=1, speed=.5, face='wide')], night=True)
# ---- mabel : third night, well, bees (night)
shot('mabel', [K((0.0, -2.8, 6.5), (6.0, -9.0, 1.5), 24, 'in', .05), K((3.2, -4.6, 1.5), (4.5, -8.6, 1.5), 32, 'in', .05), K((.2, -7.4, 1.1), (.9, -9.3, .8), 34, 'in', .05)],
     [A('mabel', 4.5, -8.2, 180, 'rub', cam=1, face='smile'), A('zombie', 4.5, -14.6, 180, 'zwalk', cam=1, speed=.4, face='wide')], night=True,
     fx=lambda lt, dur, k, ct: bees(.9, -9.3, 1.1, ct, 8, .6) if k == 2 else [])
# ---- sniff : morning, town sniffs hero (camera in the ring gap)
_sn = [(N[i], 14.0 + 2.2 * math.cos(math.radians(40 * i)), -9.6 + 2.2 * math.sin(math.radians(40 * i)), YW(14.0 + 2.2 * math.cos(math.radians(40 * i)), -9.6 + 2.2 * math.sin(math.radians(40 * i)), 14.0, -9.6)) for i in range(9)]
shot('sniff', [K((14.0, -3.6, 2.2), (14.0, -9.6, 1.2), 26, 'in', .05), K((17.2, -8.4, 1.1), (14.0, -9.6, 1.5), 34, 'in', .05), K((16.2, -6.7, 1.6), (16.2, -8.4, 1.58), 42, 'in', .05), K((12.0, -7.0, 1.7), (14.0, -9.0, 1.7), 34, 'in', .06)],
     [A(k, x, y, yw, 'sniff', face='flat', ph=i) for i, (k, x, y, yw) in enumerate(_sn)] + [A('milo', 14.0, -9.6, 180, 'stoic')] +
     [A('ivy', 16.2, -8.4, 270, 'sway', cam=2, faces=[(0, 'wide'), (.6, 'flat')], bub='bSH', bt=(.1, 1.6), bz=2.0), A('sage', 14.0, -8.6, 0, 'sway', cam=3, face='flat', bub='bNT', bt=(.2, 2.0), bz=2.2)],
     fx=PN(PNL(_sn), 0, (0, 1, 2)))
# ---- may : mayor scene
shot('may', [K((14.5, -13.8, 1.4), (16.2, -18.6, 1.5), 28, 'in', .05), K((17.2, -15.4, 1.9), (17.0, -19.2, 1.7), 36, 'in', .05), K((17.2, -15.6, 1.3), (17.0, -19.2, 1.2), 34, 'in', .06)],
     [A('milo', 15.4, -17.6, 0, 'stoic'), A('mayor', 17.0, -19.2, 180, 'point', cam=0, face='shades'), A('mayor', 17.0, -19.2, 180, 'idle', cam=1, face='shades', bub='bST', bt=(.1, 1.6), bz=2.3), A('mayor', 17.0, -19.2, 180, 'coat', cam=2, face='grin', bub='bTD', bt=(.2, 1.8), bz=2.3)])
# ---- mid : zombies march across the square (night)
_zm = [(17.0 + 2.2 * i, -11.0 + (.9 if i % 2 else -.1) + .3 * math.sin(i), 270) for i in range(6)]
shot('mid', [K((13.0, -11.0, 1.3), (22.0, -11.0, 1.3), 26, 'in', .05), K((14.0, -10.6, .4), (24.0, -11.0, .9), 24, 'in', .05, shake=.05)],
     [A(Z(i), x, y, yw, 'zwalk', speed=1.1, face='wide', ph=i) for i, (x, y, yw) in enumerate(_zm)], night=True,
     fx=lambda lt, dur, k, ct: [('geyes', 0, (30.0 - 1.0 * lt, -11.4, .9), 1, 1.0)])
# ---- wall : they gag at the cloud (crowd near camera, zombies far, cloud between)
_cr = [(N[i], 11.8 + 1.2 * (i % 3), -8.4 - 1.2 * (i // 3), 0) for i in range(9)]
_zg = [(Z(i), 12.2 + 1.4 * i, -15.2 - .3 * (i % 2), 180) for i in range(3)]
shot('wall', [K((13.0, -5.4, 1.9), (13.2, -13.6, 1.4), 26, 'in', .05, shake=.02), K((17.5, -10.5, 1.3), (13.5, -15.2, 1.3), 28, 'in', .05)],
     [A(k, x, y, yw, 'pinch', cam=0, face='scared', ph=i) for i, (k, x, y, yw) in enumerate(_cr)] + [A(k, x, y, yw, 'gag', cam=0, face='red', ph=i) for i, (k, x, y, yw) in enumerate(_zg)] +
     [A(Z(i), 12.2 + 1.4 * i, -15.2 - .3 * (i % 2), 0, 'zwalk', cam=1, speed=1.4, face='wide', ph=i) for i in range(3)], night=True,
     fx=cloudx(0, 11.6, 15.6, -12.6, 8, 1.1))
# ---- only : they look at me
shot('only', [K((16.5, -13.0, 1.5), (16.6, -11.0, 1.5), 34, 'in', .06), K((21.0, -11.8, 1.5), (10.6, -11.0, 1.4), 36, 'in', .05), K((12.6, -11.0, 1.72), (10.9, -11.0, 1.72), 50, 'in', .06)],
     [A('zombie', 16.6, -11.0, 0, 'idle', cam=0, faces=[(0, 'flat'), (.5, 'wide')]), A('zombie2', 18.0, -10.0, 0, 'idle', cam=0, face='wide')] +
     [A('milo', 10.9, -11.0, 90, 'stoic', cam=1), A('milo', 10.9, -11.0, 90, 'stoic', cam=2)] + [A(N[i], 9.2 + 1.0 * (i % 3), -13.0 + 1.4 * (i // 3), 90, 'pinch', cam=1, face='scared', ph=i) for i in range(6)] + [A('zombie', 16.2, -11.4, 270, 'idle', cam=1, face='wide'), A('zombie2', 15.2, -10.2, 270, 'idle', cam=1, face='wide')], night=True,
     fx=PN([(9.2 + 1.0 * (i % 3), -13.0 + 1.4 * (i // 3), 90) for i in range(6)], 0, (1,)))
# ---- reveal : the smell is the wall
shot('reveal', [K((13.6, -9.0, 1.3), (13.6, -12.6, 1.3), 28, 'in', .06), K((14.0, -4.6, 5.8), (14.0, -12.6, 1.0), 24, 'in', .05)],
     [A(Z(i), 11.8 + 1.4 * i, -15.6 - .3 * (i % 2), 180, 'gag', cam=1, face='red', ph=i) for i in range(4)] + [A(N[i], 11.2 + 1.2 * i, -8.6, 0, 'pinch', cam=1, face='smile', ph=i) for i in range(4)], night=True,
     fx=FXS(cloudx(0, 11.4, 16.0, -12.6, 12, 1.0), cloudx(1, 10.6, 17.0, -12.6, 14, 1.2), ONLY(0, lambda lt, dur, k, ct: [('fly', i, (13.6 + .4 * math.cos(ct * 6 + i), -12.0 + .4 * math.sin(ct * 5 + i), 1.6 + .2 * i), 1, 1.0) for i in range(5)])))
# ---- motive : mayor protects
shot('motive', [K((17.0, -16.5, 1.7), (17.0, -19.0, 1.7), 40, 'in', .05), K((11.6, -17.4, .75), (15.4, -18.8, 1.2), 30, 'in', .05)],
     [A('mayor', 17.0, -19.0, 180, 'idle', cam=0, face='smile'), A('mayor', 16.0, -18.9, 90, 'point', cam=1, face='smile'), A('milo', 14.4, -18.9, 90, 'stoic', cam=1)])
# ---- fix : stand still, deep breath
_fr = arc(12.5, -11.6, 2.5, 7, 15, 165, N)
shot('fix', [K((12.5, -7.6, .9), (12.5, -11.6, 1.5), 28, 'in', .05), K((14.5, -6.4, 1.3), (12.8, -10.6, 1.5), 40, 'in', .06)],
     [A('milo', 12.5, -11.6, 180, 'stoic')] + [A(k, x, y, yw, 'pinch', cam=0, face='scared', ph=i) for i, (k, x, y, yw) in enumerate(_fr)] +
     [A('mayor', 12.8, -9.9, 180, 'coat', cam=1, face='grin', scs=[(0, 1.0), (.9, 1.12), (1.8, 1.0)])], night=True,
     fx=PN(PNL(_fr), 0, (0,)))
# ---- res : zombies flee, Mabel rises, hug, gag-hug
shot('res', [K((24.5, -7.0, 1.5), (17.5, -11.5, 1.3), 26, 'in', .05, shake=.03), K((4.5, -6.6, .8), (4.5, -10.4, 1.9), 26, 'in', .05), K((7.4, -6.6, 1.6), (4.9, -8.8, 1.5), 34, 'in', .05), K((3.4, -6.4, 1.75), (4.9, -8.8, 1.7), 40, 'in', .06)],
     [A(Z(i), 15.0 + 1.5 * i, -12.0 + 1.1 * i, 90, 'run', cam=0, speed=3.8, face='scared', ph=i) for i in range(4)] + [A('mabel', 4.5, -10.4, 180, 'wrise', z=1.0, cam=1, face='wide'), A('mabel', 4.9, -8.8, 90, 'hug', cam=2, face='smile'), A('milo', 5.9, -8.8, 270, 'hug', cam=2),
      A('mabel', 4.9, -8.8, 90, 'hug', cam=3, faces=[(0, 'smile'), (.6, 'red')], bub='bGG', bt=(.5, 2.0), bz=2.2), A('milo', 5.9, -8.8, 270, 'hug', cam=3)],
     fx=lambda lt, dur, k, ct: (gas(14.5, -11.0, 1.0, ct, 0, 1, 10, 1.9, 1.3) if k == 0 else []) + (poof(4.5, -10.4, ct, .1, .5, 1.2) if k == 1 else []))
# ---- epi : new player arrives -> creeper
shot('epi', [K((-15.4, -2.8, 1.6), (-15.4, 1.6, 1.5), 28, 'in', .05), K((-31.5, -3.4, 1.2), (-34.0, -.4, 1.3), 30, 'in', .04), K((-30.8, -3.0, 1.2), (-30.0, -.5, 1.2), 30, 'in', .04)],
     npcs([(N[i], -18 + 1.3 * i, 1.6, 0) for i in range(5)], 'smile', 'wave', cam=0) + [A('creeper', -34.5, -.4, 90, 'walk', cam=1, speed=1.3), A('creeper', -30.2, -.4, 90, 'idle', cam=2)] +
     [A('nora', -30.0, 1.4, 0, 'sway', cam=1, face='wide')],
     fx=PN([(-18 + 1.3 * i, 1.6, 0) for i in range(5)], 0, (0,)))
# ---- may2 : coat, hiss, BOOM
shot('may2', [K((-27.9, -2.6, 1.3), (-27.8, -.2, 1.35), 30, 'in', .05), K((-31.2, -2.8, 1.65), (-30.0, -.2, 1.6), 40, 'in', .07, shake=.03), K((-22.2, -.2, 2.0), (-29.0, -.2, 1.4), 24, 'in', .04, shake=.06)],
     [A('mayor', -27.0, -.2, 90, 'coat', cam=0, face='grin'), A('creeper', -28.6, -.2, 90, 'idle', cam=0), A('creeper', -30.0, -.4, 90, 'idle', cam=1, scs=[(0, 1.0), (.5, 1.0), (1.4, 1.3)]), A('mayor', -28.0, -.2, 90, 'coat', cam=2, face='grin')],
     fx=FXS(ONLY(0, lambda lt, dur, k, ct: gas(-27.6, -.2, 1.0, ct, .5, -1, 8, 1.2)), ONLY(2, lambda lt, dur, k, ct: boom(-29.0, -.2, 1.2, ct, .18))))
# ---- cta : outro, hero centre-front
shot('cta', [K((-2.0, -4.4, 1.5), (-2.0, 0.0, 1.35), 34, 'in', .05), K((-2.0, -3.6, 1.35), (-2.0, 0.0, 1.45), 38, 'in', .05)],
     [A('milo', -2.0, 0.0, 0, 'wave', cam=0), A('milo', -2.0, 0.0, 0, 'pinch', cam=1, bub='bPW', bt=(.3, 2.2), bz=2.1), A('mayor', -.7, -.4, 0, 'coat', cam=1, face='grin')])

# ---------------------------------------------------------------- timings
lines = json.load(open(os.path.join(VO, 'lines.json'))); order = [L['id'] for L in lines]
tp = os.path.join(VO, 'timings.json'); pp = os.path.join(VO, 'phr.json')
if os.path.exists(tp): tm = {t['id']: t for t in json.load(open(tp))}
else:
    tm = {}; t = 0.2
    for L in lines:
        d = len(L['text'].split()) / 3.6; tm[L['id']] = {'start': t, 'end': t + d}; t += d + .38
PHR = json.load(open(pp)) if os.path.exists(pp) else {}
for s_ in SHOTS:
    i = order.index(s_['line']); s_['t0'] = 0.0 if i == 0 else tm[s_['line']]['start'] - 0.08
for i, s_ in enumerate(SHOTS): s_['t1'] = SHOTS[i + 1]['t0'] if i + 1 < len(SHOTS) else tm[order[-1]]['end'] + 0.7
for s_ in SHOTS:
    ph = next(L['phrases'] for L in lines if L['id'] == s_['line']); n = len(s_['cams'])
    at = [c['at'] if c['at'] is not None else j for j, c in enumerate(s_['cams'])]
    assert n <= len(ph), (s_['line'], n, len(ph))
    if s_['line'] in PHR: s_['cuts'] = [s_['t0']] + [PHR[s_['line']][at[j]] - 0.09 for j in range(1, n)]
    else:
        ts = [s_['t0'] + a_ * (s_['t1'] - s_['t0']) / len(ph) for a_ in at]; s_['cuts'] = ts
TOTAL = SHOTS[-1]['t1']; NF = int(math.ceil(TOTAL * FPS))

# ---------------------------------------------------------------- per-frame apply
def pick_face(key, prm, tl):
    if 'faces' in prm:
        e = prm['faces'][0][1]
        for (t_, ex) in prm['faces']:
            if tl >= t_: e = ex
        return e
    return prm.get('face', 'neutral' if key in ('milo', 'giant', 'creeper') else 'shades' if key == 'mayor' else 'wide')
def scale_at(prm, tl):
    if 'scs' in prm:
        ks = prm['scs']
        if tl <= ks[0][0]: return ks[0][1]
        for (t0_, v0), (t1_, v1) in zip(ks, ks[1:]):
            if tl <= t1_:
                u_ = ease((tl - t0_) / max(t1_ - t0_, 1e-6)); return v0 + (v1 - v0) * u_ + .07 * (v1 - v0) * math.sin(u_ * math.pi)
        return ks[-1][1]
    return prm.get('sc', 1.0)
def apply(f):
    t = f / FPS; si = next((i for i, s_ in enumerate(SHOTS) if s_['t0'] <= t < s_['t1']), len(SHOTS) - 1); S_ = SHOTS[si]; lt = t - S_['t0']
    cuts = S_['cuts'] + [S_['t1']]; k = max(j for j in range(len(S_['cams'])) if cuts[j] <= t + 1e-6); ct = t - cuts[k]; cd = cuts[k + 1] - cuts[k]
    for c in chars.values(): c.show(False)
    for name, d in DOORS.items(): set_face(d, None); d.piv.rotation_euler = (0, 0, 0)
    for (key, pos, yaw, kind, prm) in S_['actors']:
        if prm.get('cam') is not None and prm['cam'] != k: continue
        ch = chars[key]; tl = ct if prm.get('cam') is not None else lt
        P, fwd, dz, sh = anim(kind, tl, prm)
        fx_, fy_ = math.sin(D(yaw)), -math.cos(D(yaw)); px, py = pos[0], pos[1]
        if prm.get('to'):
            u = ease(tl / prm.get('dur', cd)); px = pos[0] + (prm['to'][0] - pos[0]) * u; py = pos[1] + (prm['to'][1] - pos[1]) * u; fwd = 0.0
        gz = pos[2]
        sm_ = scale_at(prm, tl); ch.pose((px + (fx_ * fwd + sh) * sm_, py + fy_ * fwd * sm_, gz + dz * sm_), yaw, P, sm_); ch.show(True)
        if key != 'giant' or 'face' in prm or 'faces' in prm: ch.set_face(pick_face(key, prm, tl))
    for ob in sum(PROPS.values(), []): ob.hide_render = True
    if S_['fx']:
        for (pn, idx, loc, vis, sc_, *rot) in S_['fx'](lt, S_['t1'] - S_['t0'], k, ct):
            ob = PROPS[pn][idx]; ob.location = loc; ob.rotation_euler = (0, 0, D(rot[0]) if rot else 0); ob.scale = sc_ if isinstance(sc_, tuple) else (sc_, sc_, sc_); ob.hide_render = not vis
    _bc = {k_: 0 for k_ in BUBS}; _bl = BUB_LINE.get(S_['line'])
    for (key, pos, yaw, kind, prm) in S_['actors']:
        if key == 'giant' or kind in ('faint', 'lie', 'sink') or (prm.get('cam') is not None and prm['cam'] != k): continue
        bn = prm['bub'] if 'bub' in prm else (None if (key == 'milo' and S_['line'] in BUB_NOMILO) else _bl)
        if not bn: continue
        if bn in _bc:
            if _bc[bn] >= 10: continue
            ob = PROPS[bn][_bc[bn]]; _bc[bn] += 1
        else: ob = PROPS[bn][0]
        tl_ = ct if prm.get('cam') is not None else lt
        if prm.get('bt') and not (prm['bt'][0] <= tl_ < prm['bt'][1]): continue
        sm_ = scale_at(prm, tl_)
        P_, fwd_, dz_, sh_ = anim(kind, tl_, prm); fx2, fy2 = math.sin(D(yaw)), -math.cos(D(yaw)); px_, py_ = pos[0], pos[1]
        if prm.get('to'): u_ = ease(tl_ / prm.get('dur', cd)); px_ = pos[0] + (prm['to'][0] - pos[0]) * u_; py_ = pos[1] + (prm['to'][1] - pos[1]) * u_; fwd_ = 0.0
        ob.location = (px_ + fx2 * fwd_ * sm_, py_ + fy2 * fwd_ * sm_, pos[2] + (dz_ + prm.get('bz', 2.35)) * sm_ + .12); ob.scale = (prm.get('bs', 1.0) * max(.5, sm_ ** .6),) * 3; ob.hide_render = False
    u = min(1.0, ct / max(cd, 1e-3)); c = S_['cams'][k]
    p = Vector(c['p']) + Vector(c['push']) * u; l = Vector(c['l']) + Vector(c['lpush']) * u
    if c.get('shake'): a = c['shake']; p = p + Vector((math.sin(t * 47) * a, math.sin(t * 53 + 1) * a, math.sin(t * 61 + 2) * a * .6))
    cam.location = p; cam.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = c['f']
    if DOF: cam_d.dof.focus_distance = max(.5, (l - p).length)
    for _n_ in BUBS:
        for ob in PROPS[_n_]:
            if not ob.hide_render: ob.rotation_euler = (0, 0, math.atan2(p.x - ob.location.x, -(p.y - ob.location.y)))
    night = S_['night']; sky('night' if night else 'day'); sc.view_settings.exposure = -1.0 if night else 0.0
    stars.hide_render = not night; moon.hide_render = not night
    for o in clouds_mat_objs: o.hide_render = night

def shot_frame(tok):
    a = tok[1:].split(':'); i = int(a[0]) - 1; fr = float(a[1]) if len(a) > 1 else .5; s_ = SHOTS[i]
    return int((s_['t0'] + fr * (s_['t1'] - s_['t0'])) * FPS)
def cam_frames():
    out = []
    for i, s_ in enumerate(SHOTS):
        cu = s_['cuts'] + [s_['t1']]
        for j in range(len(s_['cams'])): out.append((f"{i + 1}.{j}", int((cu[j] + .5 * (cu[j + 1] - cu[j])) * FPS)))
    return out

if mode == 'plan':
    json.dump([dict(line=x['line'], t0=x['t0'], t1=x['t1'], cuts=x['cuts']) for x in SHOTS], open(os.path.join(HERE, 'shots_blink.json'), 'w'))
    ncam = sum(len(x['cams']) for x in SHOTS); print(f'total {TOTAL:.1f}s  {NF} frames @ {FPS}  cams {ncam}  cuts/s {(ncam - 1) / TOTAL:.2f}')
elif mode == 'stills':
    todo = cam_frames() if sys.argv[3] == 'all' else [(tok, shot_frame(tok)) for tok in sys.argv[3:]]
    if sys.argv[3] == 'all' and len(sys.argv) > 4: sel = set(sys.argv[4:]); todo = [x for x in todo if x[0].split('.')[0] in sel]
    for name, f in todo:
        apply(f); sc.render.filepath = os.path.join(out, f"c_{name.replace(':', '_')}.png"); bpy.ops.render.render(write_still=True)
else:
    a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, NF - 1)
    for f in range(a, b + 1):
        p_ = os.path.join(out, f"f_{f:05d}.png")
        if os.path.exists(p_) or os.path.exists(p_[:-4] + '.jpg'): continue
        apply(f); sc.render.filepath = p_; bpy.ops.render.render(write_still=True)
    print('DONE', a, b, flush=True)
