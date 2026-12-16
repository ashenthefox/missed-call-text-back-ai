import re, os
from PIL import Image
import random
# ---- textures (16x16 pixel art)
T = '/home/claude/work/mc/tex'
def mk(name, base, noise, alpha=255, seed=1, streak=None):
    r = random.Random(seed); im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            n = r.randint(-noise, noise); c = [max(0, min(255, base[i] + n)) for i in range(3)]
            if streak and (x + y * 2) % streak == 0: c = [min(255, v + 28) for v in c]
            im.putpixel((x, y), tuple(c) + (alpha,))
    im.save(os.path.join(T, name + '.png'))
mk('blue_ice', (92, 156, 236), 16, 255, 1, 5); mk('packed_ice', (132, 176, 236), 12, 255, 2, 7)
mk('snow', (246, 250, 255), 6, 255, 3); mk('snow_gray', (196, 212, 236), 8, 255, 4); mk('ice_clear', (160, 214, 255), 10, 48, 5)
mk('rock', (112, 112, 118), 16, 255, 6); mk('snow_dim', (150, 172, 214), 8, 255, 7)

s = open('mc_bug.py').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

rep("import bug_script as blink_script", "import ice_script as blink_script")

# ------------------------------------------------------------ sign textures
cut("def t_date(d, W, H):", "def t_lab_pig(d, W, H):", '''def mksign(key, W, H, bg, bd, rows):
    def f(d, W_, H_):
        d.rectangle((0, 0, W_, H_), fill=bg); d.rectangle((8, 8, W_ - 8, H_ - 8), outline=bd, width=8)
        for (txt, sz, col, y) in rows: txt_center(d, W_, y, txt, sz, col)
    sign_tex(key, f, W, H)
WH, YL, CY_, RD, GR = (255, 255, 255), (255, 214, 10), (110, 215, 255), (255, 70, 70), (70, 255, 130)
mksign('blue', 512, 250, (14, 40, 110), (140, 215, 255), [('BLUE', 190, CY_, 20)])
mksign('nopaint', 512, 270, (30, 32, 44), (255, 70, 70), [('NO PAINT', 104, WH, 28), ('NOBODY PAINTED IT', 38, YL, 170)])
mksign('deepfreeze', 512, 300, (18, 50, 90), (255, 255, 255), [('DEEP FREEZE', 80, WH, 22), ('ICE CAVES ADDED', 52, CY_, 126), ('DEC 8', 110, YL, 176)])
mksign('real', 512, 270, (20, 60, 70), YL, [('REAL ONES', 98, WH, 24), ('BETTER SECRET', 68, YL, 150)])
mksign('snowwhite', 512, 220, (70, 90, 130), WH, [('SNOW = WHITE', 98, WH, 40), ('(full of air)', 54, CY_, 150)])
mksign('bubbles', 512, 230, (40, 60, 100), CY_, [('AIR BUBBLES', 80, WH, 30), ('inside the snow', 48, CY_, 140)])
mksign('bounce', 512, 230, (40, 40, 60), YL, [('EVERY COLOR', 76, WH, 26), ('BOUNCES OUT', 76, YL, 120)])
mksign('glacier', 512, 230, (24, 54, 100), WH, [('GLACIER', 124, CY_, 20), ('years of snow', 48, WH, 160)])
mksign('weight', 512, 230, (60, 40, 40), RD, [('WEIGHT', 112, WH, 14), ('of new snow', 56, RD, 140)])
mksign('bubout', 512, 230, (30, 50, 90), CY_, [('BUBBLES', 100, WH, 18), ('SQUEEZED OUT', 64, CY_, 140)])
mksign('dense', 512, 230, (20, 60, 130), (150, 220, 255), [('DENSE ICE', 104, CY_, 30), ('no bubbles', 52, WH, 150)])
mksign('redabs', 512, 250, (60, 14, 14), RD, [('RED', 130, RD, 6), ('ABSORBED', 72, WH, 150)])
mksign('blueout', 512, 250, (10, 30, 100), (110, 190, 255), [('BLUE', 130, CY_, 6), ('COMES OUT', 70, WH, 150)])
mksign('biggest', 512, 270, (30, 50, 90), WH, [('BIGGEST', 100, CY_, 22), ('ICE CAVE ON EARTH', 50, WH, 150)])
mksign('austria', 512, 220, (170, 30, 40), WH, [('AUSTRIA', 112, WH, 34)])
mksign('km42', 512, 230, (24, 50, 90), YL, [('42 KM', 150, YL, 8), ('LONG', 70, WH, 160)])
mksign('only1', 512, 250, (20, 60, 130), (150, 220, 255), [('ONLY 1 KM', 90, CY_, 20), ('IS ICE', 90, WH, 130)])
mksign('rock41', 512, 200, (60, 60, 66), WH, [('REST = ROCK', 80, WH, 50)])
mksign('iceland', 512, 220, (24, 70, 130), WH, [('ICELAND', 124, CY_, 40)])
mksign('winter', 512, 250, (20, 50, 110), (255, 255, 255), [('1 WINTER', 120, WH, 12), ('then it collapses', 46, CY_, 160)])
mksign('gone', 512, 220, (70, 30, 30), RD, [('GONE', 150, RD, 20)])
''')

# ------------------------------------------------------------ worlds
cut("# --- computer lab (bug short)", "# --- hill with the Statue's pedestal", '''# --- ice-cave short worlds
KINDS['bice'] = ('blue_ice',) * 3 + (0,); KINDS['pice'] = ('packed_ice',) * 3 + (0,); KINDS['snw'] = ('snow',) * 3 + (0,); KINDS['snowg'] = ('snow_gray',) * 3 + (0,); KINDS['rock'] = ('rock',) * 3 + (0,); KINDS['snwd'] = ('snow_dim',) * 3 + (0,)
def nook(X0, X1, floor, walls, HH=7):
    for x in range(X0, X1):
        for y in range(0, 11): w.blk(x, y, -1, floor(x, y), 'T')
    for x in range(X0, X1):
        for z in range(0, HH): w.blk(x, 10, z, walls(x, z))
    for y in range(0, 11):
        for z in range(0, HH): w.blk(X0, y, z, walls(y, z)); w.blk(X1 - 1, y, z, walls(y, z))
def bubbles_on(cx0, cx1, y, z0, z1, n, seed):
    rr = random.Random(seed)
    for _ in range(n):
        sz = rr.uniform(.16, .34); bx = rr.uniform(cx0 + .1, cx1 - .4); bz = rr.uniform(z0 + .1, z1 - .4)
        w.flat_box((bx, y - .07, bz), (bx + sz, y + .01, bz + sz), (1.0, 1.0, 1.0), 1.5)
def post(x, y, h=1.1): w.box((x - .07, y - .07, 0), (x + .07, y + .07, h), 'oak_planks')
# ICE CAVE x150-170
nook(150, 170, lambda x, y: 'pice' if (x * 7 + y * 3) % 5 else 'bice', lambda a, z: 'bice' if (a * 5 + z * 3) % 4 else 'pice')
for x in range(151, 169):
    for y in range(7, 10): w.blk(x, y, 5, 'pice' if (x + y) % 3 else 'bice')
for (ix, iy) in ((152.5, 8.5), (154.8, 7.6), (157.4, 9.0), (159.8, 8.0), (162.2, 9.2), (164.4, 7.8), (166.6, 8.8), (168.0, 7.4), (156.0, 8.0), (161.0, 7.3), (165.6, 9.4)):
    w.box((ix - .15, iy - .15, 4.45), (ix + .15, iy + .15, 5.0), 'blue_ice'); w.box((ix - .10, iy - .10, 3.95), (ix + .10, iy + .10, 4.45), 'blue_ice'); w.box((ix - .05, iy - .05, 3.5), (ix + .05, iy + .05, 3.95), 'blue_ice')
for cx_, hh_ in ((151.6, .9), (155.9, 1.5), (159.0, .7), (164.0, 1.3), (168.2, .9)):
    w.flat_box((cx_ - .22, 9.2, 0), (cx_ + .22, 9.9, hh_), (.22, .62, 1.0), 1.8)
for cx_ in (153.4, 158.2, 162.6, 166.2): w.flat_box((cx_ - .14, 5.2, 0), (cx_ + .14, 5.5, .5), (.22, .62, 1.0), 1.8)
sign('deepfreeze', (153.6, 9.93, 3.4), 3.4, 2.0, '-y'); sign('nopaint', (157.0, 9.93, 2.0), 2.9, 1.55, '-y'); sign('blue', (161.6, 9.93, 3.9), 4.6, 2.25, '-y'); sign('real', (166.0, 9.93, 3.4), 3.8, 2.0, '-y')
# SNOW x180-198
nook(180, 198, lambda x, y: 'snw' if (x + y) % 4 else 'snowg', lambda a, z: 'lgray')
for x in range(187, 191):
    for y in range(7, 9):
        for z in range(0, 3): w.blk(x, y, z, 'snwd')
bubbles_on(187, 191, 7.0, 0, 3, 30, 5)
for (px_, py_) in ((183.6, 4.4), (194.4, 4.8)): post(px_, py_, 1.3)
sign('snowwhite', (189.0, 9.93, 4.6), 5.0, 2.2, '-y'); sign('bubbles', (183.6, 4.3, 1.7), 2.2, 1.1, '-y'); sign('bounce', (194.4, 4.7, 1.7), 2.2, 1.1, '-y')
# GLACIER PRESS x200-220
nook(200, 220, lambda x, y: 'snw' if (x + y) % 4 else 'snowg', lambda a, z: 'rock' if (a + z) % 3 else 'stone')
for x in range(205, 208):
    for y in range(7, 8):
        for z in range(0, 4): w.blk(x, y, z, 'snwd')
bubbles_on(205, 208, 7.0, 0, 4, 18, 6)
for x in range(212, 215):
    for z in range(0, 2): w.blk(x, 7, z, 'bice')
for (px_, py_) in ((203.4, 4.8), (213.5, 4.8)): post(px_, py_, 1.3)
sign('glacier', (209.6, 9.93, 5.0), 5.0, 2.2, '-y'); sign('weight', (203.4, 4.7, 1.7), 2.2, 1.1, '-y'); sign('dense', (213.5, 4.7, 1.7), 2.2, 1.1, '-y'); sign('bubout', (209.8, 9.93, 3.0), 3.0, 1.35, '-y')
# RAY DEMO x220-240 (note: shares x220 with glacier wall)
nook(221, 240, lambda x, y: 'lgray', lambda a, z: 'gray')
w.box((226, 5.5, 0), (234, 7.0, 3.4), 'ice_clear', 1)
for (a_, b_) in (((226, 5.5, 0), (234, 5.62, .12)), ((226, 5.5, 3.28), (234, 5.62, 3.4)), ((226, 5.5, 0), (226.12, 5.62, 3.4)), ((233.88, 5.5, 0), (234, 5.62, 3.4))): w.box(a_, b_, 'blue_ice')
sign('redabs', (227.4, 9.93, 5.0), 3.0, 1.5, '-y'); sign('blueout', (236.4, 9.93, 4.4), 2.8, 1.4, '-y'); sign('dense', (232.2, 9.93, 4.9), 3.2, 1.5, '-y')
# AUSTRIA x241-266 : 42 km bar model (first block = ice, rest = rock), mountain wall behind
nook(241, 266, lambda x, y: 'snw' if (x * 3 + y) % 6 == 0 else 'grass', lambda a, z: 'lgray', 10)
for x in range(247, 257):
    for z in range(0, 2):
        for y in (6, 7): w.blk(x, y, z, 'bice' if x == 247 else ('rock' if (x + z + y) % 2 else 'stone'))
for x in range(245, 259):
    for z in range(0, 4):
        for y in (8, 9): w.blk(x, y, z, 'snw' if z == 3 else 'rock')
w.flat_box((247.0, 5.9, 0.0), (248.0, 7.1, 2.0), (.25, .68, 1.0), 1.7)
sign('biggest', (247.4, 9.93, 5.3), 4.6, 2.4, '-y'); sign('austria', (256.4, 9.93, 5.3), 4.6, 2.1, '-y'); sign('km42', (252.8, 7.93, 2.7), 3.2, 1.35, '-y'); sign('only1', (248.7, 7.93, 2.9), 2.5, 1.25, '-y'); sign('rock41', (256.0, 7.93, 1.3), 2.5, .8, '-y')
# ICELAND x266-286 : glacier cave mouth (arch) with dark glowing interior
nook(266, 286, lambda x, y: 'snw' if (x + y) % 5 else 'snowg', lambda a, z: 'bice' if (a * 3 + z) % 4 else 'pice')
for z in range(0, 5):
    for x in (270, 271, 281, 282):
        for y in (7, 8, 9): w.blk(x, y, z, 'bice' if (x + z) % 2 else 'pice')
for x in range(270, 283):
    for z in (4, 5):
        for y in (7, 8, 9): w.blk(x, y, z, 'bice' if (x + z) % 2 else 'pice')
for x in range(272, 281):
    for z in range(0, 4):
        w.blk(x, 9, z, 'blackc')
for cx_, hh_ in ((273.6, 1.3), (275.4, 2.2), (277.2, 1.1), (279.0, 1.8)):
    w.flat_box((cx_ - .24, 8.55, 0), (cx_ + .24, 9.0, hh_), (.22, .62, 1.0), 1.6)
for ix in (272.6, 274.4, 276.0, 277.8, 279.6):
    w.box((ix - .08, 8.2, 3.2), (ix + .08, 8.35, 3.95), 'blue_ice')
sign('iceland', (276.0, 9.93, 7.2), 4.6, 2.0, '-y'); sign('winter', (271.0, 6.3, 2.3), 3.0, 1.6, '-y'); sign('gone', (281.0, 6.3, 2.3), 2.4, 1.3, '-y')
''')

# ------------------------------------------------------------ shots
shots = open('ice_shots.py').read()
cut("# ================= HYBRID SHORT 1: THE FIRST COMPUTER BUG", "# ---------------------------------------------------------------- timings", shots + "\n")
open('mc_ice.py', 'w').write(s); print('mc_ice.py written', len(s.splitlines()))
