import re
s = open('mc_fart.py').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, cnt)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def rx(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S); assert n == 1, 'RX MISSING: ' + pat[:60]
rep("import fart_script as blink_script", "import creep_script as blink_script")
rep("tm[order[-1]]['end'] + 0.7", "tm[order[-1]]['end'] + 2.0")
rx(r"KINDS\.update\(\{'grass'.*?\}\)\n", "")                                   # natural block colours again
rep("SKY = {'day': ((0.86, 0.90, 0.42, 1), (0.40, 0.64, 0.40, 1))", "SKY = {'day': ((0.80, 0.90, 1.0, 1), (0.30, 0.55, 0.95, 1))")
rep("sun_d.color = (1.0, 0.96, 0.62)", "sun_d.color = (1.0, 0.97, 0.88)")
rep("rim_d.color = (0.85, 1.0, 0.75)", "rim_d.color = (0.90, 0.95, 1.0)")
# ---- sign textures
cut("def t_noblink(d, W, H):", "def t_drops(d, W, H):", """def t_noblink(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 214, 40)); d.rectangle((10, 10, W - 10, H - 10), outline=(30, 30, 30), width=10)
    txt_center(d, W, int(H * .18), 'CREEPER', 74, (20, 20, 20)); txt_center(d, W, int(H * .52), 'CROSSING', 58, (20, 20, 20)); d.rectangle((W * .40, H * .82, W * .60, H * .95), fill=(70, 160, 50))
""")
rep("_sm = {}\n", """def t_lab_pig(d, W, H):
    d.rectangle((0, 0, W, H), fill=(40, 110, 220)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 255, 255), width=8)
    txt_center(d, W, 10, 'THE PIG', 150, (255, 255, 255)); txt_center(d, W, 190, 'long. low. oink.', 64, (255, 230, 80))
def t_lab_code(d, W, H):
    d.rectangle((0, 0, W, H), fill=(12, 16, 26)); d.rectangle((8, 8, W - 8, H - 8), outline=(60, 255, 130), width=6)
    txt_center(d, W, 30, 'pig.length', 86, (60, 255, 130)); txt_center(d, W, 150, 'pig.height', 86, (60, 255, 130)); txt_center(d, W, 270, '> save_', 60, (255, 255, 255))
def t_lab_swap(d, W, H):
    d.rectangle((0, 0, W, H), fill=(12, 16, 26)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 214, 10), width=6)
    txt_center(d, W, 14, 'LENGTH', 84, (255, 214, 10)); txt_center(d, W, 130, 'HEIGHT', 84, (80, 220, 255))
    d.polygon([(W * .38, 240), (W * .50, 205), (W * .50, 275)], fill=(255, 60, 60)); d.polygon([(W * .62, 240), (W * .50, 205), (W * .50, 275)], fill=(255, 60, 60)); d.rectangle((W * .46, 225, W * .54, 255), fill=(255, 60, 60))
    txt_center(d, W, 290, 'OOPS', 70, (255, 120, 120))
def t_lab_del(d, W, H):
    d.rectangle((0, 0, W, H), fill=(30, 32, 44)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 70, 70), width=8)
    txt_center(d, W, 20, 'DELETE?', 120, (255, 90, 90)); d.ellipse((W * .36, 160, W * .64, 280), fill=(220, 30, 30), outline=(255, 255, 255), width=6); txt_center(d, W, 190, 'YES', 60, (255, 255, 255))
sign_tex('lab_pig', t_lab_pig, 512, 280); sign_tex('lab_code', t_lab_code, 512, 340); sign_tex('lab_swap', t_lab_swap, 512, 380); sign_tex('lab_del', t_lab_del, 512, 340)
_sm = {}
""")
# ---- lab room (open top so the sun lights it)
rep("# --- hill with the Statue's pedestal", """# --- dev lab (hybrid short 1): x150-170, y0-11, open top
LX0, LX1, LY0, LY1 = 150, 170, 0, 11
for x in range(LX0, LX1):
    for y in range(LY0, LY1): w.blk(x, y, -1, 'smooth' if (x + y) % 2 else 'lgray', 'T')
w.fill(LX0, LY1 - 1, 0, LX1, LY1, 5, 'cyan'); w.fill(LX0, LY0, 0, LX0 + 1, LY1, 5, 'cyan'); w.fill(LX1 - 1, LY0, 0, LX1, LY1, 5, 'cyan')
w.box((LX0 + 1, LY1 - 1.04, 0), (LX1 - 1, LY1 - 1, .5), 'oak_planks')
w.box((157.7, 4.9, 0), (160.3, 7.1, .45), 'stone_bricks'); w.box((157.8, 5.0, .45), (160.2, 7.0, .52), 'smooth_stone')
w.box((151.0, 7.6, 0), (153.6, 8.5, .74), 'oak_planks'); w.box((163.4, 7.6, 0), (166.0, 8.5, .74), 'oak_planks')
w.box((151.6, 7.9, .74), (153.0, 8.3, .80), 'black_concrete'); w.box((164.0, 7.9, .74), (165.4, 8.3, .80), 'black_concrete')
w.box((151.3, 8.55, 1.0), (153.3, 8.58, 1.1), 'black_concrete')
sign('lab_code', (152.3, LY1 - 1.05, 2.3), 2.8, 1.85, '-y'); sign('lab_swap', (156.0, LY1 - 1.05, 2.4), 2.9, 1.9, '-y'); sign('lab_pig', (159.0, LY1 - 1.05, 4.0), 2.8, 1.0, '-y'); sign('lab_del', (164.7, LY1 - 1.05, 2.3), 2.8, 1.85, '-y')
for gx in (153, 159, 165): w.box((gx - 1.0, 3.2, 4.8), (gx + 1.0, 3.4, 4.9), 'glowstone', 0, 'FKRLTB', FULL, 3.0)
# --- hill with the Statue's pedestal""")
# ---- props
rep("(1.0, .7, .25), 2.6)", "(1.0, .62, .2), 1.5)")
rep("FLY = prop_pool('fly', 8,", """def _bx(x0, x1, y0, y1, z0, z1): return ((x0, y0, z0), (x1, y1, z1))
PIGB = prop_pool('pigb', 1, [_bx(-.5, .5, -.22, .22, .22, .66), _bx(.5, .82, -.2, .2, .28, .68), _bx(-.45, -.3, -.2, -.05, 0, .22), _bx(-.45, -.3, .05, .2, 0, .22), _bx(.3, .45, -.2, -.05, 0, .22), _bx(.3, .45, .05, .2, 0, .22)], (.98, .62, .68), 1.0)
PIGS = prop_pool('pigs', 1, [_bx(.82, .9, -.12, .12, .34, .52)], (.88, .42, .52), 1.0)
PIGE = prop_pool('pige', 1, [_bx(.62, .70, -.245, -.2, .5, .58), _bx(.62, .70, .2, .245, .5, .58)], (.03, .03, .03), 1.0)
PTB = prop_pool('ptb', 1, [_bx(-.25, .25, -.22, .22, .15, 1.15), _bx(-.22, .22, -.2, .2, 1.15, 1.55), _bx(-.5, -.25, -.1, .1, .7, .85), _bx(.25, .5, -.1, .1, .7, .85), _bx(-.5, -.25, -.1, .1, .3, .45), _bx(.25, .5, -.1, .1, .3, .45)], (.98, .62, .68), 1.0)
PTS = prop_pool('pts', 1, [_bx(-.1, .1, -.3, -.2, 1.2, 1.42)], (.88, .42, .52), 1.0)
PTE = prop_pool('pte', 1, [_bx(-.17, -.09, -.235, -.2, 1.45, 1.53), _bx(.09, .17, -.235, -.2, 1.45, 1.53)], (.03, .03, .03), 1.0)
PGB = prop_pool('pgb', 1, [_bx(-.25, .25, -.22, .22, .15, 1.15), _bx(-.22, .22, -.2, .2, 1.15, 1.55), _bx(-.5, -.25, -.1, .1, .7, .85), _bx(.25, .5, -.1, .1, .7, .85), _bx(-.5, -.25, -.1, .1, .3, .45), _bx(.25, .5, -.1, .1, .3, .45)], (.30, .68, .22), 1.0)
PGS = prop_pool('pgs', 1, [_bx(-.1, .1, -.3, -.2, 1.2, 1.42)], (.18, .48, .14), 1.0)
PGE = prop_pool('pge', 1, [_bx(-.17, -.07, -.235, -.2, 1.40, 1.52), _bx(.07, .17, -.235, -.2, 1.40, 1.52)], (.03, .05, .03), 1.0)
PGM = prop_pool('pgm', 1, [_bx(-.06, .06, -.235, -.2, 1.22, 1.38), _bx(-.12, .12, -.235, -.2, 1.10, 1.22)], (.03, .05, .03), 1.0)
RUH = prop_pool('ruh', 1, [_bx(0, 1.0, -.06, .06, 0, .12)], (1.0, .25, .2), 1.3); RUV = prop_pool('ruv', 1, [_bx(-.07, .07, -.06, .06, 0, 1.0)], (.2, .55, 1.0), 1.3)
QM = prop_pool('qm', 1, [_bx(-.07, .07, -.03, .03, .40, .47), _bx(.04, .11, -.03, .03, .30, .42), _bx(-.02, .08, -.03, .03, .22, .32), _bx(-.02, .04, -.03, .03, .12, .22), _bx(-.02, .04, -.03, .03, 0, .07)], (1.0, .85, .1), 1.6)
SPK = prop_pool('spk', 6, [_bx(-.1, .1, -.02, .02, -.02, .02), _bx(-.02, .02, -.02, .02, -.1, .1)], (1.0, .85, .25), 1.6)
BULB = prop_pool('bulb', 1, [_bx(-.09, .09, -.03, .03, .1, .32), _bx(-.05, .05, -.03, .03, 0, .1)], (1.0, .95, .3), 1.6)
FLAME = prop_pool('flame', 10, [((-.5, -.5, -.5), (.5, .5, .5))], (1.0, .55, .12), 1.2); PUFF = prop_pool('puff', 10, [((-.5, -.5, -.5), (.5, .5, .5))], (.42, .42, .44), 1.0)
EXPL2 = prop_pool('expl2', 1, [((-1, -1, -1), (1, 1, 1))], (1.0, .32, .08), 1.2)
DEB = prop_pool('deb', 14, [((-.12, -.12, -.12), (.12, .12, .12))], (.55, .36, .2), 1.0); DEBG = prop_pool('debg', 14, [((-.12, -.12, -.12), (.12, .12, .12))], (.35, .72, .25), 1.0)
HUTW = prop_pool('hutw', 1, [_bx(-1.2, 1.2, -1.2, 1.2, 0, 1.4)], (.72, .52, .30), 1.0); HUTR = prop_pool('hutr', 1, [_bx(-1.4, 1.4, -1.4, 1.4, 1.4, 1.7), _bx(-.95, .95, -.95, .95, 1.7, 2.1)], (.72, .15, .12), 1.0); HUTD = prop_pool('hutd', 1, [_bx(-.3, .3, -1.23, -1.2, 0, 1.0), _bx(.5, .9, -1.23, -1.2, .6, 1.0)], (.30, .18, .08), 1.0)
FLY = prop_pool('fly', 8,""")
rep("'bed': BED, 'bedp': BEDP}", "'bed': BED, 'bedp': BEDP, 'pigb': PIGB, 'pigs': PIGS, 'pige': PIGE, 'ptb': PTB, 'pts': PTS, 'pte': PTE, 'pgb': PGB, 'pgs': PGS, 'pge': PGE, 'pgm': PGM, 'ruh': RUH, 'ruv': RUV, 'qm': QM, 'spk': SPK, 'bulb': BULB, 'expl2': EXPL2, 'flame': FLAME, 'puff': PUFF, 'deb': DEB, 'debg': DEBG, 'hutw': HUTW, 'hutr': HUTR, 'hutd': HUTD}")
rx(r"BUBS = \{[^\n]*\}\n", "BUBS = {'bWI': 'WHAT IF IT EXPLODED?!', 'bSS': 'SSSSS...', 'bOK': 'OINK?', 'bWO': 'WOAH!', 'bHM': 'HMMM'}\n")
rep("file='creeper_skin.png'", "file='creeper_face.png'")
cut("# ---- hook", "# ---------------------------------------------------------------- timings", open('creep_shots.py').read() + "\n")
open('mc_creep.py', 'w').write(s); print('mc_creep.py written', len(s.splitlines()), 'lines')
