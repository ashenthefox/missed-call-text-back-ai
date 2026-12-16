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
w.fill(CX0, CY0, -1, CX1, CY1, 0, 'white', 'T'); w.fill(CX0, CY1 - 1, 0, CX1, CY1, 4, 'wwhite'); w.fill(CX0, CY0, 0, CX0 + 1, CY1, 4, 'wwhite'); w.fill(CX1 - 1, CY0, 0, CX1, CY1, 4, 'wwhite'); w.fill(CX0, CY0, 4, CX1, CY1, 5, 'wwhite')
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
