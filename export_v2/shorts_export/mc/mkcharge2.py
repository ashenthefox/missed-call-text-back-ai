import subprocess, re
subprocess.run(['python3', 'mkcharge1.py'], check=True)
s = open('mc_charge.py').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]; s = s.replace(a, b, cnt)
# ---- sign text auto-fit
rep("    f = fnt(size); tw = d.textlength(text, font=f); d.text(((W - tw) / 2, y), text, font=f, fill=fill)",
    "    f = fnt(size)\n    while d.textlength(text, font=f) > W - 44 and size > 18: size -= 3; f = fnt(size)\n    tw = d.textlength(text, font=f); d.text(((W - tw) / 2, y + (0 if size else 0)), text, font=f, fill=fill)")
rep("txt_center(d, W, 30, 'DAYS SINCE LAST FLUSH', 58, (255, 255, 255)); txt_center(d, W, 130, '36,500', 200, (255, 214, 10))",
    "txt_center(d, W, 14, 'DAYS SINCE', 62, (255, 255, 255)); txt_center(d, W, 74, 'LAST FLUSH', 62, (255, 255, 255)); txt_center(d, W, 124, '36,500', 150, (255, 214, 10))")
rep("SIGNS = {}", """def t_stall_tp(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 245, 230)); d.rectangle((8, 8, W - 8, H - 8), outline=(200, 40, 40), width=10)
    txt_center(d, W, 30, 'TOILET PAPER', 84, (40, 40, 40)); txt_center(d, W, 150, '$500', 150, (200, 40, 40))
def t_stall_pl(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 245, 230)); d.rectangle((8, 8, W - 8, H - 8), outline=(40, 80, 200), width=10)
    txt_center(d, W, 30, 'PLUNGERS', 100, (40, 40, 40)); txt_center(d, W, 150, '$99', 150, (40, 80, 200))
def t_locked(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 214, 10)); d.rectangle((8, 8, W - 8, H - 8), outline=(20, 20, 20), width=10); txt_center(d, W, 70, 'LOCKED', 130, (20, 20, 20))
def t_rope(d, W, H):
    d.rectangle((0, 0, W, H), fill=(30, 30, 40)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 214, 10), width=8); txt_center(d, W, 40, 'DO NOT SIT', 100, (255, 255, 255))
SIGNS = {}""")
rep("sign_tex('permit', t_permit, 512, 340);", "sign_tex('stall_tp', t_stall_tp, 512, 256); sign_tex('stall_pl', t_stall_pl, 512, 256); sign_tex('locked', t_locked, 256, 128); sign_tex('rope', t_rope, 512, 200); sign_tex('permit', t_permit, 512, 340);")
rep("sign('drops', (4.5, -9.7, 2.6), 2.4, 1.6, '+y'); sign('drops', (28.5, -9.7, 2.6), 2.4, 1.6, '+y')", "sign('drops', (4.5, -8.93, 4.1), 2.6, 1.7, '+y'); sign('drops', (28.5, -8.93, 4.1), 2.6, 1.7, '+y')")
rep("txt_center(d, W, 40, 'NO POOPING', 105, (255, 255, 255)); txt_center(d, W, 190, 'IN CLASS', 90, (255, 255, 255)); txt_center(d, W, 330, 'HOLD IT = A+', 56, (255, 214, 10))", "txt_center(d, W, 34, 'NO POOPING', 100, (255, 255, 255)); txt_center(d, W, 150, 'IN CLASS', 88, (255, 255, 255)); txt_center(d, W, 268, 'HOLD IT = A+', 62, (255, 214, 10))")
# ---- toilet + museum
a = s.index("def fountain(cx, cy):"); b = s.index("fountain(4, -11); fountain(28, -11); fountain(-12, -8)")
s = s[:a] + '''def toilet(cx, cy, z0, tex='white_concrete', lid='white_wool', flip=False):
    sg = -1 if flip else 1
    def bx(x0, y0, zz0, x1, y1, zz1, t):
        ya, yb = cy + sg * y0, cy + sg * y1; w.box((cx + x0, min(ya, yb), z0 + zz0), (cx + x1, max(ya, yb), z0 + zz1), t)
    bx(-.28, -.15, 0, .28, .4, .42, tex)                                 # pedestal
    bx(-.46, -.6, .42, .46, .42, .78, tex)                                # bowl
    bx(-.42, -.55, .78, .42, .38, .86, lid)                               # seat
    bx(-.3, -.42, .79, .3, .22, .81, 'water_still')                       # water
    bx(-.4, .28, .42, .4, .55, 1.3, tex)                                  # tank
    bx(-.43, .26, 1.3, .43, .58, 1.38, lid)                               # tank lid
    bx(-.07, .1, 1.32, .07, .3, 1.42, 'gray_wool')                        # flush handle
def fountain(cx, cy):
    w.fill(cx - 1, cy - 1, 0, cx + 2, cy + 2, 1, 'sbricks'); toilet(cx + .5, cy + .5, 1.0)
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            if (x, y) == (cx, cy): continue
            for z in (1, 2, 3): w.blk(x, y, z, 'glass')
    w.fill(cx - 1, cy - 1, 4, cx + 2, cy + 2, 5, 'glass'); w.blk(cx, cy, 5, 'glow')
    for px in (cx - 2, cx + 3):
        w.box((px - .08, cy + 2.2, 0), (px + .08, cy + 2.4, 1.1), 'gold_block')
''' + s[b:]
rep("w.blk(32, -15, 1, 'gold'); w.blk(32, -15, 2, 'gold'); w.blk(32, -14, 1, 'gold')", "toilet(32.5, -14.3, 1.0, 'gold_block', 'gold_block', True)")
# ---- extras (static) before w.build()
extras = '''
# ================= extra assets =================
def stall(x, y, key, items):
    w.box((x, y, 0), (x + 4, y + 1.0, .95), 'oak_planks')
    for px in (x, x + 3.8):
        for py in (y - .1, y + .9): w.box((px, py, 0), (px + .2, py + .2, 2.7), 'oak_log')
    for i in range(8): w.box((x - .2 + .6 * i, y - .6, 2.7), (x + .4 + .6 * i, y + 1.6, 2.9), 'red_wool' if i % 2 == 0 else 'white_wool')
    sign(key, (x + 2, y - .66, 2.1), 3.0, 1.2, '-y'); items(x, y)
def tp_items(x, y):
    for i in range(7): w.box((x + .25 + .52 * i, y + .2, .95), (x + .65 + .52 * i, y + .6, 1.45), 'white_wool'); w.box((x + .38 + .52 * i, y + .3, 1.45), (x + .52 + .52 * i, y + .5, 1.47), 'oak_planks')
    for i in range(5): w.box((x + .5 + .52 * i, y + .25, 1.45), (x + .9 + .52 * i, y + .6, 1.9), 'white_wool')
def pl_items(x, y):
    for i in range(5):
        px = x + .55 + .72 * i; w.box((px + .05, y + .4, .95), (px + .12, y + .47, 1.85), 'oak_planks'); w.box((px - .12, y + .3, .95), (px + .3, y + .62, 1.22), 'red_wool')
stall(30, -5.4, 'stall_tp', tp_items); stall(-8.5, -5.4, 'stall_pl', pl_items)
for i in range(5):                                                  # locked porta-potties
    x = -27 + 2.1 * i; w.box((x, -5.3, 0), (x + 1.4, -3.9, 2.4), 'cyan_concrete'); w.box((x + .15, -5.35, .1), (x + 1.25, -5.3, 2.2), 'blue_wool')
    w.box((x - .05, -5.4, .95), (x + 1.45, -5.33, 1.1), 'iron_block'); w.box((x + .55, -5.42, .8), (x + .85, -5.33, 1.2), 'gold_block'); sign('locked', (x + .7, -5.44, 1.75), 1.0, .5, '-y')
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
for (x, y) in ((8.5, -6.8), (11.2, -6.0), (26.5, -6.1), (-1.2, -7.4), (33.5, -8.2), (21.5, -4.6)): chicken(x, y)
for (x, y) in ((-5.5, -6.8), (36.5, -6.6), (1.5, -6.9)): pig(x, y)
for (x, y) in ((38, -8), (38, -16), (-1, -17), (36, -21), (-3, -10)): tree(x, y, 4)
for (x, y) in ((-2.4, -4.6), (35.6, -4.6), (14.2, -4.7)): w.box((x - .35, y - .35, 0), (x + .35, y + .35, .9), 'oak_log'); w.box((x - .38, y - .38, .45), (x + .38, y + .38, .55), 'iron_block')   # barrels
for (x, y) in ((16.2, -8.3), (21, -18.2)): w.box((x, y, 0), (x + 1, y + 1, 1), 'hay_block_side'); w.box((x + 1, y, 0), (x + 2, y + 1, 1), 'hay_block_side')
for (x, y) in ((11.5, -2.8), (24, -2.8), (-6, 3.4)): w.box((x - .3, y - .3, 0), (x + .3, y + .3, .7), 'pumpkin_side'); w.box((x - .05, y - .05, .7), (x + .05, y + .05, .85), 'green_wool')
# sewer grate in the square
w.box((13, -14, 0), (16, -12, .06), 'black_concrete')
for i in range(7): w.box((13.15 + .42 * i, -14, .06), (13.3 + .42 * i, -12, .16), 'iron_block')
sign('rope', (4.5, -8.92, .5), 2.2, .7, '+y'); sign('rope', (28.5, -8.92, .5), 2.2, .7, '+y')
'''
i = s.rindex("\nw.build()\n"); s = s[:i] + extras + s[i:]
# ---- props: poop, stink, flies, grate eyes
_a = s.index("mbf = MB(); add_box(mbf"); _b = s.index("FOOT[0].hide_render = True", _a) + len("FOOT[0].hide_render = True")
s = s[:_a] + """mbf = MB()
add_box(mbf, (-1.5, -1.5, -14), (1.5, 1.5, -5.2), FULL, midx=1); add_box(mbf, (-1.5, -1.5, -5.2), (1.5, 1.5, 0), FULL, midx=0); add_box(mbf, (-1.52, -1.52, -5.35), (1.52, 1.52, -5.05), FULL, midx=2)
add_box(mbf, (-1.8, -1.8, 0), (1.8, 1.8, 1.4), FULL, midx=0)
for _fx, _fh in ((-1.8, 3.0), (-.83, 3.7), (.14, 3.5), (1.11, 2.8)):
    add_box(mbf, (_fx, -1.4, 1.4), (_fx + .7, 1.4, 1.4 + _fh), FULL, midx=0); add_box(mbf, (_fx - .01, -1.41, 1.4 + _fh * .5), (_fx + .71, 1.41, 1.4 + _fh * .5 + .14), FULL, midx=2); add_box(mbf, (_fx - .01, -1.41, 1.4 + _fh - .3), (_fx + .71, 1.41, 1.4 + _fh), FULL, midx=3)
add_box(mbf, (1.8, -.8, .2), (2.8, .8, 1.7), FULL, midx=0); add_box(mbf, (-1.81, -1.81, 1.2), (1.81, 1.81, 1.4), FULL, midx=2)
FOOT = [mbf.build('foot', [flat_mat((.12, .28, .08), 1.0), flat_mat((.05, .20, .24), 1.0), flat_mat((.05, .11, .035), 1.0), flat_mat((.2, .34, .14), 1.0)])]; FOOT[0].hide_render = True""" + s[_b:]
rep("PROPS = {", '''def poop_mesh():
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
STINK = prop_pool('stink', 16, [((-.1, -.1, -.1), (.1, .1, .1))], (.3, .55, .1), 1.2)
FLY = prop_pool('fly', 8, [((-.035, -.035, -.035), (.035, .035, .035))], (.02, .02, .02), 1.0)
def geyes_mesh():
    mb = MB()
    for ex in (-.62, .12):
        add_box(mb, (ex, -.1, .12), (ex + .5, .1, .56), FULL, midx=0); add_box(mb, (ex + .19, -.115, .2), (ex + .31, -.1, .5), FULL, midx=1)
    return mb.build('geyesmesh', [flat_mat((.5, 1.0, .12), 1.6), flat_mat((.02, .02, .02), 1.0)])
GEYES = [geyes_mesh() for _i in range(2)]
for _o in GEYES: _o.hide_render = True
PROPS = {'taco': TACO, 'poop': POOP, 'stink': STINK, 'fly': FLY, 'geyes': GEYES, ''')
rep("        for (pn, idx, loc, vis, sc_) in S_['fx'](lt, S_['t1'] - S_['t0'], k, ct):\n            ob = PROPS[pn][idx]; ob.location = loc; ob.scale",
    "        for (pn, idx, loc, vis, sc_, *rot) in S_['fx'](lt, S_['t1'] - S_['t0'], k, ct):\n            ob = PROPS[pn][idx]; ob.location = loc; ob.rotation_euler = (0, 0, D(rot[0]) if rot else 0); ob.scale")
open('mc_charge.py', 'w').write(s)
