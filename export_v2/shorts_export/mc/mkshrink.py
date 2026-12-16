import re, subprocess
s = open('mc_charge.py').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, cnt)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
rep("import charge_script as blink_script", "import shrink_script as blink_script")
# ---- shot table
cut("SHOTS_PLACEHOLDER = None", "# ---------------------------------------------------------------- timings", open('shrink_shots.py').read() + "\n")
# ---- theme: desert golden hour
rep("from mc_lib import *\n", """from mc_lib import *
KINDS.update({'grass': ('sand', 'sand', 'sand', 0), 'path': ('dirt',) * 3 + (0,), 'cobble': ('smooth_stone',) * 3 + (0,), 'cyan': ('white_concrete',) * 3 + (0,), 'lime': ('yellow_wool',) * 3 + (0,), 'pink': ('orange_concrete',) * 3 + (0,)})
""")
rep("SKY = {'day': ((0.80, 0.91, 1.0, 1), (0.30, 0.56, 0.98, 1))", "SKY = {'day': ((1.0, 0.74, 0.46, 1), (0.34, 0.55, 0.92, 1))")
rep("sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-35))", "sun.rotation_euler = (math.radians(63), math.radians(8), math.radians(-35)); sun_d.color = (1.0, 0.80, 0.58)")
rep("(70, 150, 50)), (5, 13, (90, 170, 60)), (8, 10, (60, 140, 45)), (11, 14, (100, 180, 65)), (13, 8, (75, 155, 55))", "(196, 160, 80)), (5, 13, (214, 176, 96)), (8, 10, (176, 140, 70)), (11, 14, (224, 188, 110)), (13, 8, (190, 150, 76))") if "(70, 150, 50)), (5, 13" in s else None
s = s.replace("(70, 150, 50)", "(196, 160, 80)").replace("(90, 170, 60)", "(214, 176, 96)").replace("(60, 140, 45)", "(176, 140, 70)").replace("(100, 180, 65)", "(224, 188, 110)").replace("(75, 155, 55)", "(190, 150, 76)")
rep("for _ in range(2600):", "for _ in range(1300):")
# ---- sign texts
rep("'DAYS SINCE', 62, (255, 255, 255)); txt_center(d, W, 74, 'LAST REAL WORD', 62, (255, 255, 255)); txt_center(d, W, 124, '36,500', 150", "'LIES TODAY', 62, (255, 255, 255)); txt_center(d, W, 74, 'SO FAR:', 62, (255, 255, 255)); txt_center(d, W, 124, '9,412', 150")
rep("'DICTIONARY', 100, (255, 255, 255)); txt_center(d, W, 150, 'MUSEUM', 120, (255, 255, 255)); txt_center(d, W, 280, 'DO NOT READ.'", "'HEIGHT', 100, (255, 255, 255)); txt_center(d, W, 150, 'CHECK', 120, (255, 255, 255)); txt_center(d, W, 280, 'STAND HERE.'")
rep("'SKIBIDI', 120, (255, 214, 10)); txt_center(d, W, 290, \"NO REAL WORDS.\"", "'TINYVILLE', 120, (255, 214, 10)); txt_center(d, W, 290, \"NO FIBS.\"")
rep("'SPEAKING', 110, (30, 30, 30)); txt_center(d, W, 130, 'PERMIT REQUIRED'", "'LYING', 110, (30, 30, 30)); txt_center(d, W, 130, 'SHRINKS YOU'")
rep("'ONLY SKIBIDI', 100, (255, 255, 255)); txt_center(d, W, 150, 'IN CLASS', 88, (255, 255, 255)); txt_center(d, W, 268, 'SKIBIDI = A+'", "'NO LYING', 100, (255, 255, 255)); txt_center(d, W, 150, 'IN CLASS', 88, (255, 255, 255)); txt_center(d, W, 268, 'TRUTH = A+'")
rep("'DICTIONARIES', 84, (40, 40, 40)); txt_center(d, W, 150, '$500', 150", "'COMPLIMENTS', 84, (40, 40, 40)); txt_center(d, W, 150, 'SOLD OUT', 150")
rep("'THESAURUS', 100, (40, 40, 40)); txt_center(d, W, 150, '$99', 150", "'WHITE LIES', 100, (40, 40, 40)); txt_center(d, W, 150, '-1 INCH', 150")
rep("'DO NOT READ', 100, (255, 255, 255))", "'TRUTH ZONE', 100, (255, 255, 255))")
rep("'DICTIONARY', 110, (20, 20, 20))", "'SHORTY', 110, (20, 20, 20))")
cut("def t_noblink(d, W, H):", "def t_drops(d, W, H):", """def t_noblink(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); txt_center(d, W, int(H * .3), 'LIE', 120, (20, 20, 20)); d.ellipse((24, 24, W - 24, H - 24), outline=(220, 30, 30), width=W // 10); d.line((W * .22, H * .22, W * .78, H * .78), fill=(220, 30, 30), width=W // 10)
""")
# ---- bubbles
rep("BUBS = {'bSK': 'SKIBIDI', 'bHI': 'HELLO!', 'bOW': 'OUCH!', 'bBR': 'BREAD', 'bNC': 'NO COMMENT', 'bSH': 'SHHH...', 'bDT': '...'}",
    "BUBS = {'bFN': \"I'M FINE!\", 'bIN': '-1 INCH', 'bLV': 'LOVED IT!', 'bSY': 'SHORTY!', 'bNH': 'NICE HAIRCUT!', 'bNG': 'NOT HUNGRY', 'bTR': 'TELL THE TRUTH...', 'bGR': 'DISGUSTING!', 'bME': 'ME TOO!', 'bLI': 'I LIED!', 'bSH': 'SHHH...', 'bDT': '...', 'bNL': 'NOT A LIE!', 'bCK': 'WHAT CAKE?'}")
rep("for _i in range(14 if _k in ('bSK', 'bHI', 'bDT') else 3):", "for _i in range(10):")
s = re.sub(r"BUB_LINE = \{[^\n]*\}\n", "BUB_LINE = {}\n", s, 1)
rep("_bc = {'bSK': 0, 'bHI': 0, 'bDT': 0}", "_bc = {k_: 0 for k_ in BUBS}")
rep("if _bc[bn] >= 13: continue", "if _bc[bn] >= 10: continue")
rep("STINK = prop_pool(", "CASS = prop_pool('cass', 2, [((-.3, -.22, 0), (.3, .22, .1))], (.25, .25, .28)); CASSF = prop_pool('cassf', 2, [((-.26, -.18, 0), (.26, .18, .08))], (.85, .6, .18))\nSTINK = prop_pool(")
rep("'foot': FOOT, 'flow': FLOW}", "'foot': FOOT, 'flow': FLOW, 'cass': CASS, 'cassf': CASSF}")
rep("flat_mat((.12, .28, .08), 1.0), flat_mat((.05, .20, .24), 1.0), flat_mat((.05, .11, .035), 1.0), flat_mat((.2, .34, .14), 1.0)", "flat_mat((.78, .56, .40), 1.0), flat_mat((.45, .30, .20), 1.0), flat_mat((.60, .40, .28), 1.0), flat_mat((.85, .65, .50), 1.0)")
rep("flat_mat((.5, 1.0, .12), 1.6)", "flat_mat((1.0, .78, .2), 1.6)")
# ---- world props
cut("# --- fountains (eye drops)", "sign('drops', (4.5, -8.93, 4.1)", """# --- height-check gazebos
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
""")
cut("def dog(x, y):", "# --- bench", """def dog(x, y):
    w.box((x - .16, y - .12, 0), (x + .16, y + .12, .2), 'stone'); w.box((x - .15, y - .1, .2), (x - .07, y - .04, .27), 'brown_wool'); w.box((x + .07, y - .1, .2), (x + .15, y - .04, .27), 'brown_wool')
    w.box((x - .1, y - .125, .08), (x - .05, y - .12, .13), 'black_concrete'); w.box((x + .05, y - .125, .08), (x + .1, y - .12, .13), 'black_concrete')
dog(1.2, -.4)
w.box((.0, -.55, 0), (.4, -.15, .12), 'white_wool'); w.box((.05, -.5, .12), (.35, -.2, .2), 'red_wool')
w.box((15.6, -18.0, 0), (15.86, -17.2, .26), 'orange_concrete'); w.box((15.65, -18.2, 0), (15.81, -18.0, .18), 'orange_concrete'); w.box((15.65, -17.2, .04), (15.81, -17.0, .22), 'green_wool')
""")
rep("w.box((-3.4, -1.15, 0), (-2.6, -.6, .5), 'cobblestone')", """for lx in (130.62, 130.95): w.box((lx, 6.86, 0), (lx + .06, 6.95, 1.0), 'oak_planks')
for lz in (.2, .42, .64, .86): w.box((130.62, 6.88, lz), (131.01, 6.93, lz + .06), 'oak_planks')""")
rep("for (x, y) in ((8.5, -6.8), (11.2, -6.0), (26.5, -6.1)", "for (x, y) in ((26.5, -6.1)")
rep("((-6, -3.5), (2, -3.5), (10, -3.5), (22, -3.5)", "((-6, -3.5), (2, -3.5), (22, -3.5)")
rep("(ex + .19, -.115, .2), (ex + .31, -.1, .5)", "(ex + .12, -.17, .15), (ex + .38, -.1, .53), FULL, midx=1); add_box(mb, (ex + .12, .1, .15), (ex + .38, .17, .53)")
rep("w.blk(fx, -17, 0, 'pink'); w.blk(fx, -14, 0, 'pink')", "w.blk(fx, -17, 0, 'pink')")
rep("'giant': ('zombie', 15.0)", "'giant': ('grandpa wick', 15.0)")
# ---- walk
cut("    elif kind in ('walk', 'run'):", "    elif kind == 'wave':", """    elif kind in ('walk', 'run'):
        run = kind == 'run'; sp = p.get('speed', 4.2 if run else 1.6); L_ = .75
        om = max(1.9 * sp, 8.0) if run else max(3.4 * sp, 5.0)
        A_ = min(max(sp / (L_ * om) * 1.15, .14), .95 if run else .62); th = lt * om; s = math.sin(th); ad = math.degrees(A_)
        lag = .35 if run else .55; arm = ad * (1.15 if run else .8)
        P['legR'] = (ad * s, 0, 0); P['legL'] = (-ad * s, 0, 0)
        P['armR'] = (-arm * math.sin(th - lag), 0, 0); P['armL'] = (arm * math.sin(th - lag), 0, 0)
        P['upper'] = ((8 + 5 * min(1, sp / 4.2)) if run else 3, 0, 4 * s * (1.6 if run else 1.0)); P['head'] = (0, 0, -3 * s)
        fwd = sp * lt; dz = -L_ * (1 - math.cos(A_ * s)) + (.10 if run else .03) * (1 - abs(s))
""")
# ---- scale support
rep("def apply(f):", """def scale_at(prm, tl):
    if 'scs' in prm:
        ks = prm['scs']
        if tl <= ks[0][0]: return ks[0][1]
        for (t0_, v0), (t1_, v1) in zip(ks, ks[1:]):
            if tl <= t1_:
                u_ = ease((tl - t0_) / max(t1_ - t0_, 1e-6)); return v0 + (v1 - v0) * u_ + .07 * (v1 - v0) * math.sin(u_ * math.pi)
        return ks[-1][1]
    return prm.get('sc', 1.0)
def apply(f):""")
rep("ch.pose((px + fx_ * fwd + sh, py + fy_ * fwd, gz + dz), yaw, P); ch.show(True)", "sm_ = scale_at(prm, tl); ch.pose((px + (fx_ * fwd + sh) * sm_, py + fy_ * fwd * sm_, gz + dz * sm_), yaw, P, sm_); ch.show(True)")
rep("        tl_ = ct if prm.get('cam') is not None else lt\n", "        tl_ = ct if prm.get('cam') is not None else lt\n        if prm.get('bt') and not (prm['bt'][0] <= tl_ < prm['bt'][1]): continue\n        sm_ = scale_at(prm, tl_)\n")
rep("ob.location = (px_ + fx2 * fwd_, py_ + fy2 * fwd_, pos[2] + dz_ + prm.get('bz', 2.35)); ob.scale = (prm.get('bs', 1.0),) * 3; ob.hide_render = False",
    "ob.location = (px_ + fx2 * fwd_ * sm_, py_ + fy2 * fwd_ * sm_, pos[2] + (dz_ + prm.get('bz', 2.35)) * sm_ + .12); ob.scale = (prm.get('bs', 1.0) * max(.5, sm_ ** .6),) * 3; ob.hide_render = False")
open('mc_shrink.py', 'w').write(s)
# lib: scale support
l = open('mc_lib.py').read()
if 's.sc0' not in l:
    l = l.replace("s.name = name; sc = scale * 0.9375 / 16;", "s.name = name; sc = scale * 0.9375 / 16; s.sc0 = sc;", 1)
    l = l.replace("    def pose(s, pos, yaw, p, scale_mul=1.0):\n        s.root.location = pos;", "    def pose(s, pos, yaw, p, scale_mul=1.0):\n        s.root.scale = (s.sc0 * scale_mul,) * 3; s.root.location = pos;", 1)
    assert 's.sc0 * scale_mul' in l and 's.sc0 = sc' in l
    open('mc_lib.py', 'w').write(l)
print('ok')
