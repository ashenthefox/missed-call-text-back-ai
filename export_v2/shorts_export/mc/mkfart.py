import re, subprocess
s = open('mc_shrink.py').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, cnt)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def rx(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S); assert n == 1, 'RX MISSING: ' + pat[:60]
rep("import shrink_script as blink_script", "import fart_script as blink_script")
cut("SHOTS_PLACEHOLDER = None", "# ---------------------------------------------------------------- timings", open('fart_shots.py').read() + "\n")
# ---- theme: sickly green-yellow dusk
rx(r"KINDS\.update\(\{'grass'.*?\}\)\n", "KINDS.update({'grass': ('fgrass_top', 'fgrass_side', 'dirt', 0), 'path': ('dirt',) * 3 + (0,), 'cobble': ('smooth_stone',) * 3 + (0,), 'cyan': ('lime_concrete',) * 3 + (0,), 'lime': ('green_wool',) * 3 + (0,), 'pink': ('brown_wool',) * 3 + (0,), 'orange': ('yellow_wool',) * 3 + (0,), 'yellowc': ('light_gray_wool',) * 3 + (0,)})\n")
rep("SKY = {'day': ((1.0, 0.74, 0.46, 1), (0.34, 0.55, 0.92, 1)), 'night': ((0.10, 0.13, 0.30, 1), (0.025, 0.035, 0.12, 1))}",
    "SKY = {'day': ((0.86, 0.90, 0.42, 1), (0.40, 0.64, 0.40, 1)), 'night': ((0.07, 0.15, 0.10, 1), (0.015, 0.045, 0.035, 1))}")
rep("sun.rotation_euler = (math.radians(63), math.radians(8), math.radians(-35)); sun_d.color = (1.0, 0.80, 0.58)",
    "sun.rotation_euler = (math.radians(58), math.radians(8), math.radians(-35)); sun_d.color = (1.0, 0.96, 0.62)\n    rim_d = bpy.data.lights.new('rim', 'SUN'); rim_d.energy = float(os.environ.get('RIM', 1.3)); rim_d.angle = math.radians(2); rim_d.color = (0.85, 1.0, 0.75); rim = bpy.data.objects.new('rim', rim_d); sc.collection.objects.link(rim); rim.rotation_euler = (math.radians(52), math.radians(-8), math.radians(145))")
for a, b in (("(196, 160, 80)", "(168, 176, 60)"), ("(214, 176, 96)", "(190, 196, 80)"), ("(176, 140, 70)", "(140, 156, 52)"), ("(224, 188, 110)", "(206, 206, 96)"), ("(190, 150, 76)", "(160, 170, 64)")):
    rep(a, b)
rep("(cx + sx, cy + sy, cz + 2.2), (1, 1, 1), 1.0)", "(cx + sx, cy + sy, cz + 2.2), (.82, .92, .55), 1.0)")
# ---- signs
rep("'LIES TODAY', 62, (255, 255, 255)); txt_center(d, W, 74, 'SO FAR:', 62, (255, 255, 255)); txt_center(d, W, 124, '9,412', 150", "'DAYS WITHOUT', 62, (255, 255, 255)); txt_center(d, W, 74, 'ZOMBIES:', 62, (255, 255, 255)); txt_center(d, W, 124, '22,995', 150")
cut("def t_noblink(d, W, H):", "def t_drops(d, W, H):", """def t_noblink(d, W, H):
    d.rectangle((0, 0, W, H), fill=(255, 255, 255)); txt_center(d, W, int(H * .14), 'NO', 110, (20, 20, 20)); txt_center(d, W, int(H * .5), 'CANDLES', 62, (20, 20, 20)); d.ellipse((24, 24, W - 24, H - 24), outline=(220, 30, 30), width=W // 12); d.line((W * .22, H * .22, W * .78, H * .78), fill=(220, 30, 30), width=W // 12)
""")
rep("'HEIGHT', 100, (255, 255, 255)); txt_center(d, W, 150, 'CHECK', 120, (255, 255, 255)); txt_center(d, W, 280, 'STAND HERE.'", "'THE WELL', 100, (255, 255, 255)); txt_center(d, W, 150, 'WASH UP', 120, (255, 255, 255)); txt_center(d, W, 280, 'HERE. FREE.'")
rep("'TINYVILLE', 120, (255, 214, 10)); txt_center(d, W, 290, \"NO FIBS.\"", "'WHIFFBURG', 120, (255, 214, 10)); txt_center(d, W, 290, \"STAND STILL.\"")
rep("'LYING', 110, (30, 30, 30)); txt_center(d, W, 130, 'SHRINKS YOU'", "'GAS ALARM', 110, (30, 30, 30)); txt_center(d, W, 130, 'WELCOME MAT'")
rep("'COMPLIMENTS', 84, (40, 40, 40)); txt_center(d, W, 150, 'SOLD OUT', 150", "'BAKERY', 100, (40, 40, 40)); txt_center(d, W, 150, 'HOT BREAD', 100")
rep("'WHITE LIES', 100, (40, 40, 40)); txt_center(d, W, 150, '-1 INCH', 150", "'CLOTHESPINS', 84, (40, 40, 40)); txt_center(d, W, 150, '2 FOR 1', 150")
rep("'TRUTH ZONE', 100, (255, 255, 255))", "'WASH AT OWN RISK', 100, (255, 255, 255))")
rep("sign_tex('nick', t_nick, 512, 160)", """def t_gate(d, W, H):
    d.rectangle((0, 0, W, H), fill=(240, 220, 120)); d.rectangle((10, 10, W - 10, H - 10), outline=(60, 40, 20), width=8)
    txt_center(d, W, 30, 'NO WALLS.', 100, (40, 30, 20)); txt_center(d, W, 140, 'NO GUARDS.', 100, (40, 30, 20)); txt_center(d, W, 262, 'ASK THE MAYOR.', 56, (190, 40, 30))
sign_tex('gate', t_gate, 512, 340); post_sign('gate', 37.5, -3.5, '-y', 2.6, 2.4)
sign_tex('nick', t_nick, 512, 160)""")
rx(r"for i in range\(5\):\s+# locked porta-potties.*?(?=for bx in range\(-30, 40, 4\):)", "")
cut("dog(1.2, -.4)", "# --- bench", "")
rep("# --- bench", """# --- fart-town extras: gas-alarm mat, hay pile, hive, lunch tables, east gate
w.box((-31.9, -1.5, 0), (-29.9, -.4, .06), 'red_wool'); w.box((-29.5, -1.7, 0), (-29.0, -1.2, .55), 'red_wool'); w.box((-29.4, -1.6, .55), (-29.1, -1.3, .7), 'gold_block')
w.fill(-19, 4, 0, -14, 9, 1, 'hay'); w.fill(-18, 5, 1, -15, 8, 2, 'hay'); w.fill(-17, 6, 2, -16, 7, 3, 'hay')
w.box((.6, -9.6, 0), (1.2, -9.0, .5), 'yellow_wool'); w.box((.55, -9.65, .5), (1.25, -8.95, .62), 'brown_wool')
for ty in (-14.3, -11.8):
    w.box((30.4, ty, 1.75), (34.6, ty + .7, 1.85), 'oak_planks')
    for tx in (30.5, 34.3): w.box((tx, ty + .1, 1), (tx + .15, ty + .25, 1.75), 'oak_planks'); w.box((tx, ty + .45, 1), (tx + .15, ty + .6, 1.75), 'oak_planks')
post_sign('permit', -24.5, -3.6, '-y', 1.8, 1.8)
# --- bench""")
# ---- props
rep("FLY = prop_pool('fly', 8,", """GAS = prop_pool('gas', 24, [((-.22, -.22, -.22), (.22, .22, .22))], (.62, .80, .18), 1.1)
PIN = prop_pool('pin', 40, [((-.045, -.03, -.05), (.045, .03, .05))], (.95, .22, .08), 1.2)
BEE = prop_pool('bee', 10, [((-.04, -.04, -.04), (.04, .04, .04))], (1.0, .8, .1), 1.5)
EXPL = prop_pool('expl', 1, [((-1, -1, -1), (1, 1, 1))], (1.0, .7, .25), 2.6)
BED = prop_pool('bed', 1, [((-.45, -.3, 0), (.45, .3, .2))], (.8, .12, .12), 1.0); BEDP = prop_pool('bedp', 1, [((-.12, -.22, .2), (.12, .22, .3))], (.95, .95, .95), 1.0)
FLY = prop_pool('fly', 8,""")
rep("'cass': CASS, 'cassf': CASSF}", "'cass': CASS, 'cassf': CASSF, 'gas': GAS, 'pin': PIN, 'bee': BEE, 'expl': EXPL, 'bed': BED, 'bedp': BEDP}")
rx(r"BUBS = \{[^\n]*\}\n", "BUBS = {'bPW': 'PEE-YEW!', 'bNN': 'NO! NO! NO!', 'bAL': 'GAS ALARM!', 'bST': 'STAND STILL!', 'bTD': 'TRADITION!', 'bNT': 'SMELLS LIKE NOTHING', 'bGG': '*GAG*', 'bSH': 'SHHH...', 'bDT': '...', 'bWO': 'WOAH!', 'bHM': 'HMMM'}\n")
rep("ROSTER['zombie']['file'] = 'zombie_fix.png'", "ROSTER['zombie']['file'] = 'zombie_fix.png'; ROSTER['creeper'] = dict(name='Creeper', file='creeper_skin.png', slim=False); ROSTER['ashen']['file'] = 'ashen_lit.png'")
rep("'pablo': ('pablo', 1.0)}", "'pablo': ('pablo', 1.0), 'mabel': ('mabel', 1.0), 'zombie': ('zombie', 1.0), 'creeper': ('creeper', 1.0), 'zombie2': ('zombie', 1.0), 'zombie3': ('zombie', 1.0), 'zombie4': ('zombie', 1.0), 'zombie5': ('zombie', 1.0), 'zombie6': ('zombie', 1.0), 'zombie7': ('zombie', 1.0), 'zombie8': ('zombie', 1.0)}")
rep("'neutral' if key in ('milo', 'giant')", "'neutral' if key in ('milo', 'giant', 'creeper')")
rep("    elif kind == 'gsit':", """    elif kind == 'coat':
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
    elif kind == 'gsit':""")
open('mc_fart.py', 'w').write(s); print('mc_fart.py written', len(s.splitlines()), 'lines')
