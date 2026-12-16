import re
s = open('mc_blink.py').read()
def rep(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b, 1)
# ---- textures
rep("""    txt_center(d, W, 30, 'DAYS WITHOUT A BLINK', 66, (255, 255, 255))""", """    txt_center(d, W, 30, 'DAYS SINCE LAST FLUSH', 58, (255, 255, 255))""")
def toilet_icon(): pass
rep("def t_noblink(d, W, H):\n    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); pic_eye(d, W // 2, H // 2, W // 5);",
    "def pic_toilet(d, cx, cy, u):\n    d.rectangle((cx - u * .9, cy - u * 1.5, cx + u * .9, cy - u * .5), fill=(120, 120, 130), outline=(20, 20, 20), width=max(2, int(u * .1)))\n    d.ellipse((cx - u * 1.1, cy - u * .6, cx + u * 1.1, cy + u * .7), fill=(235, 235, 245), outline=(20, 20, 20), width=max(2, int(u * .1))); d.rectangle((cx - u * .5, cy + u * .6, cx + u * .5, cy + u * 1.3), fill=(235, 235, 245), outline=(20, 20, 20), width=max(2, int(u * .1)))\ndef t_noblink(d, W, H):\n    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); pic_toilet(d, W // 2, H // 2, W // 6);")
rep("'EYE DROPS', 120, (255, 255, 255)); txt_center(d, W, 170, 'FREE. USE OFTEN.', 60, (255, 255, 255))", "'TOILET', 120, (255, 255, 255)); txt_center(d, W, 150, 'MUSEUM', 120, (255, 255, 255)); txt_center(d, W, 280, 'DO NOT SIT.', 56, (255, 230, 80))")
rep("    for i, x in enumerate((90, 256, 420)): d.polygon([(x, 250), (x - 26, 300), (x + 26, 300)], fill=(190, 230, 255)); d.ellipse((x - 26, 280, x + 26, 330), fill=(190, 230, 255))\n", "")
rep("'BLINKLESS', 130, (255, 214, 10)); txt_center(d, W, 290, \"DON'T BLINK.\"", "'HOLDVILLE', 110, (255, 214, 10)); txt_center(d, W, 290, \"DON'T POOP.\"")
rep("'SUNGLASSES', 90, (30, 30, 30)); txt_center(d, W, 130, 'PERMIT REQUIRED'", "'FLUSH', 110, (30, 30, 30)); txt_center(d, W, 130, 'PERMIT REQUIRED'")
rep("    d.rounded_rectangle((100, 240, 230, 320), 24, fill=(15, 15, 15)); d.rounded_rectangle((282, 240, 412, 320), 24, fill=(15, 15, 15)); d.rectangle((230, 262, 282, 276), fill=(15, 15, 15))", "    pic_toilet(d, 256, 262, 36)")
rep("'NO BLINKING', 120, (255, 255, 255)); txt_center(d, W, 190, 'IN CLASS', 90, (255, 255, 255)); txt_center(d, W, 330, 'EYES OPEN = A+'", "'NO POOPING', 105, (255, 255, 255)); txt_center(d, W, 190, 'IN CLASS', 90, (255, 255, 255)); txt_center(d, W, 330, 'HOLD IT = A+'")
# ---- museum instead of fountains
a = s.index("def fountain(cx, cy):"); b = s.index("sign('drops', (4.5")
s = s[:a] + """def fountain(cx, cy):
    w.fill(cx - 1, cy - 1, 0, cx + 2, cy + 2, 1, 'sbricks'); w.blk(cx, cy, 1, 'white'); w.blk(cx, cy, 2, 'wwhite'); w.blk(cx, cy + 1, 1, 'white'); w.blk(cx, cy + 1, 2, 'white'); w.blk(cx, cy + 1, 3, 'wwhite')
    for x in range(cx - 1, cx + 2):
        for y in range(cy - 1, cy + 2):
            if (x, y) in ((cx, cy), (cx, cy + 1)): continue
            for z in (1, 2, 3): w.blk(x, y, z, 'glass')
    w.fill(cx - 1, cy - 1, 4, cx + 2, cy + 2, 5, 'glass')
fountain(4, -11); fountain(28, -11); fountain(-12, -8)
# mayor's private bathroom (golden toilet hut)
w.fill(30, -16, 0, 35, -11, 1, 'planks'); w.fill(30, -16, 1, 35, -15, 4, 'planks'); w.fill(30, -16, 1, 31, -11, 4, 'planks'); w.fill(34, -16, 1, 35, -11, 4, 'planks'); w.fill(30, -16, 4, 35, -11, 5, 'spruce')
w.blk(32, -15, 1, 'gold'); w.blk(32, -15, 2, 'gold'); w.blk(32, -14, 1, 'gold')
for x in (30, 34):
    for z in (3,): w.blk(x, -11, z, 'glow')
w.blk(32, -14, 1, 'gold') if False else None
# bushes with guards
for bx in (16, 19, 22): w.fill(bx, -6, 0, bx + 2, -5, 2, 'leaves')
""" + s[b:]
rep("sign('drops', (4.5, -8.7, 1.9), 2.4, 1.6, '+y'); sign('drops', (28.5, -8.7, 1.9), 2.4, 1.6, '+y')", "sign('drops', (4.5, -9.7, 2.6), 2.4, 1.6, '+y'); sign('drops', (28.5, -9.7, 2.6), 2.4, 1.6, '+y')")
# ---- props: green arm, flowers
a = s.index("mbf = MB(); add_box(mbf"); b = s.index("PROPS = {")
s = s[:a] + """mbf = MB(); add_box(mbf, (-1.5, -1.5, -14), (1.5, 1.5, 0), FULL); add_box(mbf, (-2.0, -2.0, 0), (2.0, 2.0, 2.6), FULL); FOOT = [mbf.build('foot', [flat_mat((.07, .20, .05), 1.0)])]; FOOT[0].hide_render = True
FLOW = prop_pool('flow', 14, [((-.18, -.18, -.18), (.18, .18, .18))], (1, .45, .75), 1.4)
""" + s[b:]
rep("'foot': FOOT}", "'foot': FOOT, 'flow': FLOW}")
rep("ROSTER = {r['name'].lower(): r for r in json.load(open(os.path.join(HERE, 'roster.json')))}", "ROSTER = {r['name'].lower(): r for r in json.load(open(os.path.join(HERE, 'roster.json')))}; ROSTER['zombie']['file'] = 'zombie_fix.png'")
rep("'giant': ('iron golem', 14.0)", "'giant': ('zombie', 15.0)")
# ---- anim additions
rep("    return P, fwd, dz, sh\n# ---------------------------------------------------------------- shot table", """    elif kind == 'hold':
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
# ---------------------------------------------------------------- shot table""")
rep("import blink_script", "import charge_script as blink_script")
# giant face
rep("        if key != 'giant': ch.set_face(pick_face(key, prm, tl))", "        if key != 'giant' or 'face' in prm or 'faces' in prm: ch.set_face(pick_face(key, prm, tl))")
# ---- new shot table
a = s.index("GX, GY0 = 42, 92"); b = s.index("# ---------------------------------------------------------------- timings")
NEW = open('charge_shots.py').read()
s = s[:a] + NEW + s[b:]
open('mc_charge.py', 'w').write(s)
