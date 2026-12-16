"""'In this town, you must say goodbye to every door' - Minecraft Gelo-format short.
usage: python mc_town.py <outdir> plan|stills|anim [args]
  stills: frame numbers or sN (middle of shot N) or sN:0.2 (fraction)   anim: a b (frame range, resumable)
env: W H SPP FPS VO(dir with timings.json)"""
import bpy, math, json, os, sys, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mc_lib import *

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
    sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-35))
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
SKY = {'day': ((0.80, 0.91, 1.0, 1), (0.30, 0.56, 0.98, 1)), 'night': ((0.10, 0.13, 0.30, 1), (0.025, 0.035, 0.12, 1))}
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
    f = fnt(size); tw = d.textlength(text, font=f); d.text(((W - tw) / 2, y), text, font=f, fill=fill)
def t_score(d, W, H):
    d.rectangle((0, 0, W, H), fill=(18, 22, 40)); d.rectangle((10, 10, W - 10, H - 10), outline=(255, 214, 10), width=8)
    txt_center(d, W, 30, 'DAYS WITHOUT A BLINK', 66, (255, 255, 255)); txt_center(d, W, 130, '36,500', 200, (255, 214, 10))
def t_noblink(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); pic_eye(d, W // 2, H // 2, W // 5); d.ellipse((24, 24, W - 24, H - 24), outline=(220, 30, 30), width=W // 10); d.line((W * .22, H * .22, W * .78, H * .78), fill=(220, 30, 30), width=W // 10)
def t_drops(d, W, H):
    d.rectangle((0, 0, W, H), fill=(40, 120, 230)); txt_center(d, W, 20, 'EYE DROPS', 120, (255, 255, 255)); txt_center(d, W, 170, 'FREE. USE OFTEN.', 60, (255, 255, 255))
    for i, x in enumerate((90, 256, 420)): d.polygon([(x, 250), (x - 26, 300), (x + 26, 300)], fill=(190, 230, 255)); d.ellipse((x - 26, 280, x + 26, 330), fill=(190, 230, 255))
def t_welcome(d, W, H):
    d.rectangle((0, 0, W, H), fill=(120, 80, 40)); d.rectangle((10, 10, W - 10, H - 10), outline=(255, 230, 160), width=8)
    txt_center(d, W, 40, 'WELCOME TO', 80, (255, 245, 220)); txt_center(d, W, 130, 'BLINKLESS', 130, (255, 214, 10)); txt_center(d, W, 290, "DON'T BLINK.", 70, (255, 90, 80))
def t_permit(d, W, H):
    d.rectangle((0, 0, W, H), fill=(240, 240, 240)); d.rectangle((10, 10, W - 10, H - 10), outline=(30, 30, 30), width=8)
    txt_center(d, W, 30, 'SUNGLASSES', 90, (30, 30, 30)); txt_center(d, W, 130, 'PERMIT REQUIRED', 70, (200, 30, 30))
    d.rounded_rectangle((100, 240, 230, 320), 24, fill=(15, 15, 15)); d.rounded_rectangle((282, 240, 412, 320), 24, fill=(15, 15, 15)); d.rectangle((230, 262, 282, 276), fill=(15, 15, 15))
def t_board(d, W, H):
    d.rectangle((0, 0, W, H), fill=(28, 70, 48)); d.rectangle((8, 8, W - 8, H - 8), outline=(150, 100, 50), width=14)
    txt_center(d, W, 40, 'NO BLINKING', 120, (255, 255, 255)); txt_center(d, W, 190, 'IN CLASS', 90, (255, 255, 255)); txt_center(d, W, 330, 'EYES OPEN = A+', 56, (255, 214, 10))
def t_clock(d, W, H):
    d.rectangle((0, 0, W, H), fill=(245, 240, 225)); d.ellipse((12, 12, W - 12, H - 12), outline=(40, 30, 20), width=14)
    for i in range(12):
        a = math.radians(i * 30); d.line((W / 2 + math.sin(a) * W * .38, H / 2 - math.cos(a) * H * .38, W / 2 + math.sin(a) * W * .46, H / 2 - math.cos(a) * H * .46), fill=(40, 30, 20), width=10)
    d.line((W / 2, H / 2, W / 2, H * .18), fill=(40, 30, 20), width=16); d.line((W / 2, H / 2, W * .74, H * .56), fill=(40, 30, 20), width=16)
SIGNS = {}
def sign_tex(key, fn, W=512, H=256): SIGNS[key] = make_tex(key, W, H, fn); return SIGNS[key]
sign_tex('score', t_score, 512, 256); sign_tex('noblink', t_noblink, 256, 256); sign_tex('drops', t_drops, 512, 340); sign_tex('welcome', t_welcome, 512, 384)
sign_tex('permit', t_permit, 512, 340); sign_tex('board', t_board, 512, 400); sign_tex('clock', t_clock, 256, 256)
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
# --- fountains (eye drops)
def fountain(cx, cy):
    w.fill(cx - 1, cy - 1, 0, cx + 2, cy + 2, 1, 'sbricks'); w.fill(cx - 1, cy - 1, 1, cx + 2, cy + 2, 2, 'water'); w.fill(cx, cy, 1, cx + 1, cy + 1, 4, 'wblue'); w.fill(cx - 1, cy - 1, 1, cx + 2, cy - 0, 2, 'sbricks')
fountain(4, -10); fountain(28, -10); fountain(-12, -6)
sign('drops', (4.5, -8.7, 1.9), 2.4, 1.6, '+y'); sign('drops', (28.5, -8.7, 1.9), 2.4, 1.6, '+y')
# --- signs on posts
for (x, y) in ((-6, -3.5), (2, -3.5), (10, -3.5), (22, -3.5), (-20, -3.5), (31, 3)): post_sign('noblink', x, y, '-y')
post_sign('welcome', -35, -3.5, '+x' if False else '-y', 3.2, 2.6)
post_sign('permit', 12, -3.8, '-y', 1.8, 1.8)
# --- lamp posts
for x in range(-30, 44, 8):
    w.box((x - .1, -3.1, 0), (x + .1, -2.9, 3), 'oak_planks'); w.blk(int(x - .5), -4, 3, 'glow') if False else w.box((x - .3, -3.3, 3), (x + .3, -2.7, 3.6), 'glowstone', 0, 'FKRLTB', FULL, 3.0)
# --- wedding arch + flowers
for ax in (21, 25): w.fill(ax, -16, 0, ax + 1, -15, 4, 'wwhite')
w.fill(21, -16, 4, 26, -15, 5, 'wwhite')
for fx in range(21, 26): w.blk(fx, -17, 0, 'pink'); w.blk(fx, -14, 0, 'pink')
# --- dog (static, staring at a wall) at x -7..-5, y 6.2 area is house wall; place dog near house B wall
def dog(x, y):
    w.box((x - .35, y - .75, .35), (x + .35, y + .15, .75), 'brown_wool'); w.box((x - .22, y + .1, .5), (x + .22, y + .55, .95), 'brown_wool'); w.box((x - .12, y + .5, .5), (x + .12, y + .62, .7), 'light_gray_wool')
    for (lx, ly) in ((-.3, -.7), (.2, -.7), (-.3, 0), (.2, 0)): w.box((x + lx, y + ly, 0), (x + lx + .12, y + ly + .12, .35), 'brown_wool')
    w.box((x - .05, y - 1.1, .55), (x + .05, y - .75, .7), 'brown_wool')
dog(-1.5, 2.35)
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
for bx_, bh_, bc in ((2, 9, (70, 150, 50)), (5, 13, (90, 170, 60)), (8, 10, (60, 140, 45)), (11, 14, (100, 180, 65)), (13, 8, (75, 155, 55))):
    td.rectangle((bx_, 16 - bh_, bx_ + 1, 15), fill=bc + (255,))
tim.save(tuft_p)
mbt = MB(); trng = random.Random(3)
for _ in range(2600):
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
    w.flat_box((cx, cy, cz), (cx + sx, cy + sy, cz + 2.2), (1, 1, 1), 1.0)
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
mbf = MB(); add_box(mbf, (-2.2, -4.5, 0), (2.2, 4.5, 3.2), FULL); FOOT = [mbf.build('foot', [tex_mat(os.path.join(HERE, 'tex', 'smooth_stone.png'), False)])]; FOOT[0].hide_render = True
PROPS = {'excl': EXCL, 'tear': TEARS, 'hat': HAT, 'dust': DUST, 'water': WATER, 'foot': FOOT}

# ---------------------------------------------------------------- cast
ROSTER = {r['name'].lower(): r for r in json.load(open(os.path.join(HERE, 'roster.json')))}
CAST = {'milo': ('ashen', 1.0), 'nora': ('nora', 1.0), 'hank': ('hank', 1.0), 'gus': ('gus', 1.0), 'marge': ('marge', 1.0), 'dot': ('dot', 0.8), 'mayor': ('mayor pea', 1.0),
        'giant': ('iron golem', 14.0), 'kofi': ('kofi', 1.0), 'piper': ('piper', 1.0), 'biff': ('biff', 1.0), 'juno': ('juno', 1.0), 'wren': ('wren', 1.0),
        'finn': ('finn', 1.0), 'otis': ('otis', 1.0), 'skye': ('skye', 1.0), 'ziggy': ('ziggy', 1.0), 'pip': ('pip', 0.9), 'dash': ('dash', 1.0), 'bo': ('bo', 0.85),
        'lila': ('lila', 1.0), 'rocco': ('rocco', 1.0), 'sage': ('sage', 1.0), 'tilly': ('tilly', 1.0), 'bram': ('bram', 1.0), 'cleo': ('cleo', 1.0), 'ivy': ('ivy', 1.0), 'pablo': ('pablo', 1.0)}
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
        sp = p.get('speed', 1.6 if kind == 'walk' else 4.2); f = sp * (3.2 if kind == 'walk' else 2.5); amp = 34 if kind == 'walk' else 55; s = math.sin(lt * f)
        P['legR'] = (amp * s, 0, 0); P['legL'] = (-amp * s, 0, 0); P['armR'] = (-amp * s * .9, 0, 0); P['armL'] = (amp * s * .9, 0, 0)
        if kind == 'run': P['upper'] = (8, 0, 0)
        fwd = sp * lt; dz = 0.03 * abs(s) * (2 if kind == 'run' else 1)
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

    elif kind == 'gsit':
        P['legR'] = (-90, 0, 0); P['legL'] = (-90, 0, 0); P['armR'] = (-122 + S(lt, 3, 3), 0, 0); P['armL'] = (-122 + S(lt, 3, 3, 1), 0, 0); P['head'] = (24 + S(lt, 2, 2), 0, 0); P['upper'] = (6, 0, 0); dz = -9.3
    elif kind == 'gup':
        k = ease(lt / p.get('dur', 1.2)); P['legR'] = (-90 * (1 - k), 0, 0); P['legL'] = (-90 * (1 - k), 0, 0); P['armR'] = (-122 * (1 - k) - 10 * k, 0, 0); P['armL'] = (-122 * (1 - k) - 10 * k, 0, 0); P['head'] = (24 * (1 - k), 0, 0); dz = -9.3 * (1 - k); sh = .07 * math.sin(lt * 25) * (1 - k)
    return P, fwd, dz, sh
# ---------------------------------------------------------------- shot table
import blink_script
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
GX, GY0 = 42, 92
GSIT = lambda y=GY0, x=GX: A('giant', x, y, 0, 'gsit', z=hz(x, y))
def line_up(xs, y, keys, yaw=0, face='wide', kind='stare'): return [A(k, x, y + .35 * math.sin(i * 1.7), yaw, kind, ph=i * .9, face=face) for i, (x, k) in enumerate(zip(xs, keys))]
CROWD = line_up([6 + 3.1 * i for i in range(12)], -.5, NPCS)

shot('hook', [K((26, -9, 2.6), (30, 38, 12), 24, 'in', .03), K((24, -3.4, 1.55), (24, 0, 1.5), 50, 'in', .06), K((24, -4, 13), (42, 94, 27), 70, 'in', .06)],
     CROWD + [GSIT()])
shot('g1', [K((103.0, 1.2, 1.9), (102, 5.1, .7), 30, 'in', .08)], [A('nora', 102, 4.3, 0, 'lie', z=.62, dz=0, face='wide')])
shot('g2', [K((3.4, -5.0, 1.7), (4.3, -9.6, 1.3), 30, 'in', .08)],
     [A('marge', 2.6, -7.6, 180, 'drop', face='shut'), A('kofi', 6.1, -7.6, 180, 'drop', face='shut'), A('piper', 4.4, -7.0, 180, 'stare', face='wide')],
     fx=lambda lt, dur, k, ct: [('tear', i, (2.6 + (i % 2) * 3.5 + .02, -7.95, 1.9 - ((ct * 1.6 + i * .21) % .5)), 1, 1) for i in range(4)])
shot('g3', [K((17, -11.5, 2.4), (17, -21, 4.6), 26, 'in', .05)], [A('mayor', 14.2, -17.6, 0, 'stare', face='shades'), A('bram', 20.5, -17.6, 0, 'stare', face='wide')])
shot('g4', [K((1.6, 1.3, .75), (-1.5, 2.4, .6), 40, 'in', .06)], [A('dot', 1.0, .6, 0, 'stare', face='wide')])
shot('g5', [K((23, -8.5, 1.9), (23, -15.5, 1.5), 32, 'in', .07)],
     [A('wren', 22.0, -14.8, -90, 'stare', face='wide'), A('finn', 24.0, -14.8, 90, 'stare', face='wide')] + line_up([19.4, 20.6, 25.6, 26.8], -12.0, ['skye', 'otis', 'ziggy', 'dash'], 0, 'wide'),
     fx=lambda lt, dur, k, ct: [('tear', i, (22.0 + (i % 2) * 2.0 + .3 * (1 if i % 2 else -1), -14.5, 1.65 - ((ct * 1.2 + i * .19) % .6)), 1, 1) for i in range(4)])
shot('g6', [K((12.5, -7.6, 1.7), (12.5, -3.8, 1.75), 42, 'in', .07)], [A('mayor', 14.6, -2.0, 0, 'stare', face='shades')])
shot('they', [K((28, -6, 1.7), (30, 5, 1.8), 30, 'in', .05), K((24, -4, 13), (42, 94, 27), 70, 'in', .06)], line_up([22 + 3.2 * i for i in range(5)], -.2, NPCS[:5]) + [GSIT()])
shot('moved', [K((-9, -3.2, 1.45), (-8, 1.5, 1.4), 30, 'pan', .5), K((-5.2, -2.0, 1.66), (-4, 0.4, 1.62), 50, 'in', .05)],
     [A('milo', -8.6, -.2, 0, 'walk', cam=0, speed=1.6), A('milo', -4.0, .4, 0, 'idle', cam=1, face='neutral')] + line_up([-12, -10, -6.5, -3], 1.2, NPCS[:4]))
shot('broke', [K((-3, -4.4, 1.6), (-3, 0, 1.5), 40, 'in', .06), K((-3, -1.5, 1.66), (-3, 0, 1.62), 80, 'in', .04)],
     [A('milo', -3, 0, 0, 'rub', cam=0), A('milo', -3, 0, 0, 'idle', cam=1, faces=[(0, 'wide'), (.18, 'shut'), (.46, 'wide')])] + line_up([-6.5, -.8], .8, NPCS[4:6], 0, 'wide'))
shot('crowd', [K((10, -8, 2.2), (30, 40, 12), 26, 'in', .03), K((9.5, -3.4, 1.4), (9.5, 0.2, 1.1), 40, 'in', .05), K((4.2, -3.2, 1.45), (4.2, 0, 1.2), 44, 'in', .06)],
     CROWD[:8] + [A('gus', 9.5, .2, 0, 'faint', cam=1, t0=.25, face='scared'), A('marge', 4.2, .4, 0, 'point', cam=2, face='wide'), A('dot', 4.2, -.8, 0, 'stare', cam=2, face='wide'),
                  A('hank', 7.5, .6, 0, 'gasp', cam=1, face='scared')] + [GSIT()],
     fx=lambda lt, dur, k, ct: [('excl', 0, (9.5, .2, 2.2), 1, 1)] if k == 1 and ct > .3 else [])
shot('school', [K((127, -2.0, 2.6), (127, 9, 2.0), 26, 'in', .05), K((123.5, 2.0, 1.8), (131.4, 7.2, 1.0), 28, 'pan', .5), K((130.4, 2.6, 1.5), (130.4, 7.2, 1.35), 46, 'in', .05)],
     [A(k, 122.7 + 4 * (i % 3) + .5, 3.1 + 2.1 * (i // 3), 180, 'stare', z=-.0, face='wide', ph=i) for i, k in enumerate(NPCS[:6])] +
     [A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, z=0, cam=1, face='neutral'), A('milo', 131.2, 7.1, 180, 'sit', sdz=-.18, cam=2, face='neutral')] +
     [A('kofi', 129.8, 4.0, 0, 'point', cam=2, face='wide'), A('piper', 131.2, 4.0, 0, 'point', cam=2, face='wide')])
shot('omen', [K((12, -7, 2.0), (20, 5, 1.5), 26, 'in', .05), K((24, -4, 12), (42, 94, 25), 70, 'in', .05), K((24, -6, 3), (42, 62, 20), 44, 'in', .05)],
     line_up([10 + 3.1 * i for i in range(6)], -.2, NPCS[:6]) + [GSIT(), A('giant', 42, 66, 0, 'gsit', z=hz(42, 66), cam=2), A('giant', 42, 92, 0, 'gcry', z=hz(42, 92)) if False else GSIT()],
     fx=lambda lt, dur, k, ct: [('tear', i, (42 + (i % 2 * 2 - 1) * 2.2, 90.8 - .8 * (i // 2), hz(42, 92) + 8 - ((ct * 2.5 + i * .3) % 6)), 1, 6.0) for i in range(6)] if k == 1 else [],
     night=True)
shot('thu', [K((15.5, -4.5, 1.5), (15.5, .5, 1.4), 40, 'in', .05), K((14.8, -2.4, 1.28), (14.8, .3, 1.2), 56, 'in', .05), K((14.8, -1.8, 1.4), (14.8, .3, 1.35), 90, 'in', .04)],
     [A('pip', 14.8, .3, 0, 'idle', cam=0, face='wide'), A('pip', 14.8, .3, 0, 'sneeze', cam=1, faces=[(0, 'wide'), (.5, 'shut'), (.95, 'wide')]), A('pip', 14.8, .3, 0, 'idle', cam=2, faces=[(0, 'wide'), (.12, 'shut'), (.5, 'wide')])] + line_up([8, 11, 18.5, 21.5], .8, NPCS[:4]),
     fx=lambda lt, dur, k, ct: [('hat', 0, (14.8, .3, 1.72), 1, 1)])
def step_fx(lt, dur, k, ct):
    out = []
    if k == 1: out.append(('foot', 0, (14.8, .4, 14 - 14 * ease(ct / .85)), 1, 1))
    if k == 2:
        out.append(('foot', 0, (14.8, .4, 0), 1, 1)); out.append(('hat', 0, (18.6, 1.9, .2 + 1.2 * (1 - abs(ease(ct / .45) * 2 - 1))), 1, 1))
        out += [('dust', i, (14.8 + math.cos(i * .63) * (2.2 + 3 * ct), .4 + math.sin(i * .63) * (4.6 + 3 * ct), .6 + .8 * ct), 1, .5 + ct * 1.2) for i in range(10)]
    return out
shot('step', [K((20, -6, 1.8), (20, 3, 1.6), 30, 'st', shake=.09), K((14.8, -2.7, .4), (14.8, .5, 10), 22, 'st', shake=.05), K((17.5, -7, 2.2), (14.8, .3, 1.3), 30, 'in', .05, shake=.04)],
     line_up([8, 11, 18.5, 21.5, 24.5], 1.2, NPCS[4:9], 0, 'scared', 'panic'), fx=step_fx)
shot('ult', [K((14, -9, 22), (14, -9, 0), 30, 'in', .08), K((12, -3.3, 1.95), (12.6, .1, 1.85), 56, 'in', .06), K((18, -8, 2.0), (42, 38, 18), 50, 'in', .05), K((7, -6, 1.8), (12, .1, 1.8), 34, 'in', .05), K((14, -17, 6), (14, -9.5, 1.0), 34, 'in', .04)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), A('milo', 14, -9, 0, 'idle', cam=4, face='neutral')] + [A(k, 14 + 3.0 * math.cos(math.radians(a)), -9 + 3.0 * math.sin(math.radians(a)), face(14 + 3.0 * math.cos(math.radians(a)), -9 + 3.0 * math.sin(math.radians(a)), 14, -9) if False else 0, 'stare', cam=0, ph=i, face='wide') for i, (k, a) in enumerate(zip(NPCS[:10], range(0, 360, 36)))] +
     [A('mayor', 12.6, .1, 0, 'point', cam=1, face='shades'), A('mayor', 12.6, .1, 0, 'point', cam=3, face='shades'), A('giant', 42, 40, 0, 'gsit', z=hz(42, 40), cam=2)])
shot('mid', [K((14, -17, 3), (20, -6, 2), 30, 'in', .05), K((30, -10, 3), (42, 60, 28), 50, 'in', .05)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='neutral'), A('giant', 42, 60, 0, 'gup', z=hz(42, 60), cam=1, dur=1.2)], night=True)
shot('real', [K((24, -6, .4), (40, 4, 14), 20, 'in', .04), K((6, -12, 2.5), (30, -8, 12), 20, 'in', .04), K((14, -14.5, 1.3), (14, 2, 14), 22, 'in', .05)],
     [A('giant', 40, 8, 0, 'gwalk', cam=0, f=0.0), A('giant', 34, -2, 0, 'greach', cam=1), A('giant', 14, 4, 0, 'greach', cam=2), A('milo', 14, -9.2, 0, 'idle', cam=2, faces=[(0, 'scared'), (.7, 'shut')])] + [A('tilly', 5, -12, 0, 'stare', cam=1, face='wide')], night=True)
shot('reveal', [K((13.4, -11.6, 1.8), (14, -9, 1.7), 54, 'in', .05), K((22, -14, 5), (40, 4, 18), 26, 'in', .04), K((24, -6, 3), (40, 6, 16), 32, 'in', .04), K((30, -4, 5), (38, 0, 18), 30, 'in', .04)],
     [A('milo', 14, -9, 0, 'idle', cam=0, face='wide'), A('giant', 40, 4, 0, 'cover', cam=1), A('giant', 40, 4, 0, 'gcry', cam=2), A('giant', 38, 0, 0, 'cover', cam=3)], night=True,
     fx=lambda lt, dur, k, ct: [('tear', i, (40 + (i % 2 * 2 - 1) * 1.9, 2.2 - .6 * (i // 2), 14 - ((ct * 3 + i * .31) % 6)), 1, 6.0) for i in range(6)] if k == 2 else [])
shot('fix', [K((14, -14.5, 1.7), (14, -10.6, 1.8), 34, 'in', .05), K((14, -17.5, 2.4), (14, -8, 1.4), 26, 'in', .05), K((14, -16, .7), (14, -10.5, .9), 36, 'in', .05)],
     [A('milo', 14, -10.6, 0, 'wave', cam=0, face='smile')] + [A(k, 14 + 2.6 * math.cos(math.radians(a)), -10.6 + 2.6 * math.sin(math.radians(a)), 0, 'wave2', cam=0, ph=i, face='smile') for i, (k, a) in enumerate(zip(NPCS[:6], range(20, 160, 24)))] +
     [A(k, 14 + 3.2 * math.cos(math.radians(a)), -10.6 + 3.2 * math.sin(math.radians(a)), 0, 'stare', cam=1, ph=i, face='shut') for i, (k, a) in enumerate(zip(NPCS[:9], range(0, 360, 40)))] +
     [A(k, 14 + 2.2 * math.cos(math.radians(a)), -10.6 + 2.2 * math.sin(math.radians(a)), 0, 'cry', cam=2, ph=i, face='cry') for i, (k, a) in enumerate(zip(NPCS[:5], range(-30, 230, 60)))],
     fx=lambda lt, dur, k, ct: [('water', 0, (0, 0, 0), 1, (1, 1, .02 if k < 2 else .02 + .7 * ease(ct / (dur / 3 * .9))))] if k == 2 else [])
shot('fin', [K((8, -19, 2), (14, -8, 8), 22, 'in', .04), K((17, -14, 2.2), (14, -8.5, 7.5), 26, 'in', .04), K((5, -18, 1.5), (14, -8, 12), 22, 'in', .04)],
     [A('giant', 14, -2, 0, 'gwalk', cam=0, f=2.2, to=(14, -10), dur=1.4), A('giant', 14, -9, 0, 'greach', cam=1), A('pip', 9.0, -8.2, 0, 'wave', cam=1, face='smile'), A('giant', 14, -9, 0, 'gwave', cam=2), A('milo', 8.5, -11, 0, 'wave', cam=2, face='smile')],
     fx=lambda lt, dur, k, ct: [('water', 0, (0, 0, 0), 1, (1, 1, .55))])
shot('epi', [K((14, -14.5, 1.4), (14, -9.2, 1.0), 40, 'in', .05), K((4.4, -4.6, 1.6), (4.4, -8.6, 1.4), 42, 'in', .06)],
     [A(k, 14 + 2.0 * math.cos(math.radians(a)), -9.2 + 1.6 * math.sin(math.radians(a)), 0, 'jump', cam=0, ph=i, faces=[(0, 'smile'), (.3, 'shut'), (.5, 'smile'), (.8, 'shut'), (1.0, 'smile')]) for i, (k, a) in enumerate(zip(NPCS[:6], range(0, 360, 60)))] +
     [A('marge', 4.4, -7.4, 180, 'drop', cam=1, face='shut'), A('kofi', 6.4, -7.6, 180, 'stare', cam=1, face='smile')],
     fx=lambda lt, dur, k, ct: ([('tear', i, (4.4 + .1 * i - .3, -7.55, 1.85 - ((ct * 2 + i * .17) % .5)), 1, 1.4) for i in range(4)] if k == 1 else []) + [('water', 0, (0, 0, 0), 1, (1, 1, .14))])
shot('mayor', [K((12, -3.3, 1.95), (12.6, .1, 1.85), 58, 'in', .06), K((12.6, -1.6, 1.88), (12.6, .1, 1.86), 90, 'in', .04), K((10, -5, 1.8), (13, .1, 1.7), 34, 'in', .05)],
     [A('mayor', 12.6, .1, 0, 'idle', cam=0, face='shades'), A('mayor', 12.6, .1, 0, 'idle', cam=1, faces=[(0, 'shades'), (.3, 'flat'), (.55, 'shades')]), A('mayor', 12.6, .1, 0, 'idle', cam=2, face='shades')] + line_up([7, 9.4, 15.8, 18.2], .8, NPCS[:4], 0, 'wide'))
shot('cta', [K((14, -12.6, 1.7), (14, -9, 1.62), 36, 'in', .05), K((14, -11.0, 1.7), (14, -9, 1.66), 70, 'in', .03)],
     [A('milo', 14, -9, 0, 'point', cam=0, face='smile'), A('milo', 14, -9, 0, 'idle', cam=1, faces=[(0, 'smile'), (.45, 'shut'), (1.2, 'smile')])] +
     line_up([9, 11.4, 16.6, 19], -8.2, NPCS[:4], 0, 'smile', 'wave2'))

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
    return prm.get('face', 'neutral' if key in ('milo', 'giant') else 'shades' if key == 'mayor' else 'wide')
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
        ch.pose((px + fx_ * fwd + sh, py + fy_ * fwd, gz + dz), yaw, P); ch.show(True)
        if key != 'giant': ch.set_face(pick_face(key, prm, tl))
    for ob in sum(PROPS.values(), []): ob.hide_render = True
    if S_['fx']:
        for (pn, idx, loc, vis, sc_) in S_['fx'](lt, S_['t1'] - S_['t0'], k, ct):
            ob = PROPS[pn][idx]; ob.location = loc; ob.scale = sc_ if isinstance(sc_, tuple) else (sc_, sc_, sc_); ob.hide_render = not vis
    u = min(1.0, ct / max(cd, 1e-3)); c = S_['cams'][k]
    p = Vector(c['p']) + Vector(c['push']) * u; l = Vector(c['l']) + Vector(c['lpush']) * u
    if c.get('shake'): a = c['shake']; p = p + Vector((math.sin(t * 47) * a, math.sin(t * 53 + 1) * a, math.sin(t * 61 + 2) * a * .6))
    cam.location = p; cam.rotation_euler = (l - p).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = c['f']
    if DOF: cam_d.dof.focus_distance = max(.5, (l - p).length)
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
