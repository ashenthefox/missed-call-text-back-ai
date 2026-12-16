import re
s = open('mc_creep.py').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def rx(pat, new):
    global s
    s, n = re.subn(pat, lambda m: new, s, count=1, flags=re.S); assert n == 1, 'RX MISSING: ' + pat[:60]
rep("import creep_script as blink_script", "import bug_script as blink_script")
# ---- sign textures
rep("def t_lab_pig(d, W, H):", """def t_date(d, W, H):
    d.rectangle((0, 0, W, H), fill=(30, 60, 150)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 255, 255), width=8)
    txt_center(d, W, 12, 'SEPT 9', 96, (255, 255, 255)); txt_center(d, W, 112, '1947', 170, (255, 214, 10))
def t_mark2(d, W, H):
    d.rectangle((0, 0, W, H), fill=(12, 16, 26)); d.rectangle((8, 8, W - 8, H - 8), outline=(60, 255, 130), width=6)
    txt_center(d, W, 14, 'HARVARD', 84, (255, 255, 255)); txt_center(d, W, 100, 'MARK II', 150, (60, 255, 130))
def t_relay70(d, W, H):
    d.rectangle((0, 0, W, H), fill=(235, 235, 235)); d.rectangle((8, 8, W - 8, H - 8), outline=(220, 40, 40), width=12)
    txt_center(d, W, 14, 'RELAY #70', 112, (200, 30, 30)); txt_center(d, W, 150, 'PANEL F', 100, (20, 20, 20))
def t_log(d, W, H):
    d.rectangle((0, 0, W, H), fill=(250, 244, 222)); d.rectangle((6, 6, W - 6, H - 6), outline=(120, 90, 60), width=6)
    for yy in range(70, H - 40, 52): d.line((24, yy, W - 24, yy), fill=(190, 205, 225), width=3)
    txt_center(d, W, 14, '15:45  Relay #70', 52, (40, 40, 60)); txt_center(d, W, 76, 'Panel F  (moth) in relay', 46, (40, 40, 60))
    txt_center(d, W, int(H * .70), 'First actual case of', 56, (20, 20, 120)); txt_center(d, W, int(H * .84), 'bug being found.', 56, (20, 20, 120))
def t_fault(d, W, H):
    d.rectangle((0, 0, W, H), fill=(40, 70, 110)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 214, 10), width=8)
    txt_center(d, W, 24, 'FAULT = BUG', 100, (255, 255, 255)); txt_center(d, W, 150, 'old engineer slang', 54, (255, 214, 10))
def t_edison(d, W, H):
    d.rectangle((0, 0, W, H), fill=(110, 70, 40)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 230, 150), width=8)
    txt_center(d, W, 18, 'THOMAS EDISON', 92, (255, 255, 255)); txt_center(d, W, 130, 'wrote the word BUG', 56, (255, 230, 150))
def t_y1878(d, W, H):
    d.rectangle((0, 0, W, H), fill=(60, 40, 25)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 214, 10), width=8)
    txt_center(d, W, 4, '1878', 170, (255, 214, 10)); txt_center(d, W, 205, '69 YEARS BEFORE', 54, (255, 255, 255)); txt_center(d, W, 266, 'THE MOTH', 60, (255, 120, 120))
def t_myth(d, W, H):
    d.rectangle((0, 0, W, H), fill=(30, 32, 44)); d.rectangle((8, 8, W - 8, H - 8), outline=(255, 70, 70), width=8)
    txt_center(d, W, 26, 'THE MOTH', 86, (255, 255, 255)); txt_center(d, W, 124, 'INVENTED BUG', 78, (255, 255, 255))
    d.line((40, 30, W - 40, H - 40), fill=(255, 50, 50), width=18); d.line((W - 40, 30, 40, H - 40), fill=(255, 50, 50), width=18)
def t_smith(d, W, H):
    d.rectangle((0, 0, W, H), fill=(235, 235, 240)); d.rectangle((8, 8, W - 8, H - 8), outline=(30, 50, 110), width=10)
    txt_center(d, W, 14, 'SMITHSONIAN', 118, (30, 50, 110)); txt_center(d, W, 148, 'National Museum of American History', 44, (60, 60, 80))
def t_err(d, W, H):
    d.rectangle((0, 0, W, H), fill=(8, 10, 14)); d.rectangle((6, 6, W - 6, H - 6), outline=(90, 90, 100), width=6)
    txt_center(d, W, 14, 'ERROR', 150, (255, 70, 70)); txt_center(d, W, 190, '> bug found_', 54, (60, 255, 130))
sign_tex('date', t_date, 512, 330); sign_tex('mark2', t_mark2, 512, 260); sign_tex('relay70', t_relay70, 512, 270); sign_tex('log', t_log, 512, 440)
sign_tex('fault', t_fault, 512, 250); sign_tex('edison', t_edison, 512, 210); sign_tex('y1878', t_y1878, 512, 350); sign_tex('myth', t_myth, 512, 260)
sign_tex('smith', t_smith, 512, 210); sign_tex('err', t_err, 512, 270)
def t_lab_pig(d, W, H):""")
# ---- worlds: computer lab, museum, edison nook
cut("# --- dev lab (hybrid short 1)", "# --- hill with the Statue's pedestal", """# --- computer lab (bug short): x150-170, y0-11, open top
LX0, LX1, LY0, LY1 = 150, 170, 0, 11
for x in range(LX0, LX1):
    for y in range(LY0, LY1): w.blk(x, y, -1, 'smooth' if (x + y) % 2 else 'lgray', 'T')
w.fill(LX0, LY1 - 1, 0, LX1, LY1, 6, 'cyan'); w.fill(LX0, LY0, 0, LX0 + 1, LY1, 6, 'cyan'); w.fill(LX1 - 1, LY0, 0, LX1, LY1, 6, 'cyan')
for ci in range(6):
    cx0 = 151 + ci * 3.0
    w.box((cx0 + .05, 9.0, 0), (cx0 + 2.95, 9.9, 3.2), 'gray_wool')
    for r in range(5):
        for c in range(8):
            lit = (ci * 7 + r * 3 + c * 5) % 4 == 0
            w.box((cx0 + .3 + c * .3, 8.94, .4 + r * .5), (cx0 + .3 + c * .3 + .18, 9.0, .4 + r * .5 + .18), 'glowstone' if lit else 'black_concrete', 0, 'FKRLTB', FULL, 2.4 if lit else 1.0)
for (a_, b_) in (((163.05, 9.0, 3.0), (165.95, 9.06, 3.2)), ((163.05, 9.0, 0.05), (165.95, 9.06, .25)), ((163.05, 9.0, 0.25), (163.25, 9.06, 3.0)), ((165.75, 9.0, 0.25), (165.95, 9.06, 3.0))): w.box(a_, b_, 'red_concrete')
w.box((163.75, 8.52, 1.3), (165.25, 9.0, 2.5), 'glass', 1)
w.box((164.00, 8.62, 1.5), (164.25, 8.88, 2.3), 'iron_block'); w.box((164.75, 8.62, 1.5), (165.0, 8.88, 2.3), 'iron_block'); w.box((163.9, 8.55, 1.2), (165.1, 8.95, 1.3), 'iron_block')
w.box((163.95, 8.9, 2.5), (165.05, 9.0, 2.62), 'red_concrete')
w.box((LX0 + 1, LY1 - 1.04, 0), (LX1 - 1, LY1 - 1, .5), 'oak_planks')
w.box((164.1, 4.3, 0), (164.9, 4.9, .9), 'oak_planks'); w.box((163.2, 4.1, .9), (165.8, 5.0, 1.0), 'oak_planks'); w.box((163.4, 4.95, 1.0), (165.6, 5.05, 2.95), 'white_concrete')
w.box((151.4, 7.4, 0), (154.8, 8.4, .75), 'oak_planks'); w.box((152.2, 7.7, .75), (153.8, 8.0, 1.0), 'black_concrete'); w.box((151.9, 7.7, 1.0), (154.1, 7.9, 2.25), 'black_concrete')
sign('date', (156.0, 9.93, 4.25), 3.6, 1.6, '-y'); sign('mark2', (160.3, 9.93, 4.25), 4.2, 1.6, '-y'); sign('relay70', (164.5, 9.93, 4.25), 3.2, 1.6, '-y')
sign('fault', (168.95, 3.3, 2.2), 3.4, 1.7, '-x'); sign('myth', (168.95, 7.2, 2.2), 3.4, 1.7, '-x')
sign('log', (164.5, 4.93, 1.95), 2.1, 1.8, '-y'); sign('err', (153.0, 7.66, 1.65), 2.0, 1.15, '-y')
# --- museum nook: x180-198
for x in range(180, 198):
    for y in range(0, 11): w.blk(x, y, -1, 'white' if (x + y) % 2 else 'lgray', 'T')
w.fill(180, 10, 0, 198, 11, 6, 'sbricks'); w.fill(180, 0, 0, 181, 11, 6, 'sbricks'); w.fill(197, 0, 0, 198, 11, 6, 'sbricks')
for cx_ in (183.0, 192.0): w.box((cx_, 8.6, 0), (cx_ + 1.0, 9.6, 5.6), 'white_concrete')
w.box((186.5, 6.0, 0), (189.5, 8.0, .9), 'smooth_stone'); w.box((186.3, 5.8, .9), (189.7, 8.2, 1.0), 'stone_bricks'); w.box((187.0, 7.55, 1.0), (189.0, 7.65, 2.75), 'white_concrete')
sign('log', (188.0, 7.53, 1.9), 1.9, 1.63, '-y'); sign('smith', (188.0, 9.93, 4.0), 3.6, 1.48, '-y')
# --- edison nook: x200-216
for x in range(200, 216):
    for y in range(0, 11): w.blk(x, y, -1, 'planks', 'T')
w.fill(200, 10, 0, 216, 11, 6, 'bricks'); w.fill(200, 0, 0, 201, 11, 6, 'bricks'); w.fill(215, 0, 0, 216, 11, 6, 'bricks')
w.box((203.2, 6.2, 0), (208.8, 7.4, .8), 'oak_planks'); w.box((205.0, 6.5, .8), (206.6, 7.1, .84), 'white_concrete')
sign('edison', (206.0, 9.93, 4.3), 4.0, 1.6, '-y'); sign('y1878', (206.0, 9.93, 2.0), 3.5, 2.4, '-y')
""")
# ---- props
rep("FLAME = prop_pool('flame'", """MOTHW = prop_pool('mothw', 1, [((-.44, -.02, .02), (-.03, .02, .26)), ((.03, -.02, .02), (.44, .02, .26)), ((-.32, -.02, -.24), (-.03, .02, .02)), ((.03, -.02, -.24), (.32, .02, .02))], (.74, .62, .44), 1.0)
MOTHD = prop_pool('mothd', 1, [((-.34, -.03, .09), (-.22, .03, .19)), ((.22, -.03, .09), (.34, .03, .19)), ((-.44, -.025, .22), (-.03, .025, .26)), ((.03, -.025, .22), (.44, .025, .26)), ((-.22, -.03, -.16), (-.12, .03, -.08)), ((.12, -.03, -.16), (.22, .03, -.08))], (.30, .20, .12), 1.0)
MOTHB = prop_pool('mothb', 1, [((-.05, -.05, -.24), (.05, .05, .24)), ((-.15, -.03, .24), (-.11, .03, .42)), ((.11, -.03, .24), (.15, .03, .42)), ((-.17, -.03, .40), (-.09, .03, .44)), ((.09, -.03, .40), (.17, .03, .44))], (.24, .17, .11), 1.0)
TAPE = prop_pool('tape', 1, [((-.5, -.07, .13), (.5, -.01, .25)), ((-.5, -.07, -.27), (.5, -.01, -.15))], (1.0, .9, .5), 1.0)
ARROW = prop_pool('arrow', 1, [((-.05, -.05, .3), (.05, .05, .9)), ((-.17, -.05, .15), (.17, .05, .3)), ((-.1, -.05, .05), (.1, .05, .15)), ((-.04, -.05, 0), (.04, .05, .05))], (1.0, .12, .12), 1.6)
TW = prop_pool('tw', 1, [((-.07, -.02, 0), (-.03, .02, 1.0)), ((.03, -.02, 0), (.07, .02, 1.0))], (.78, .8, .86), 1.0)
FLAME = prop_pool('flame'""")
rep("'pigb': PIGB,", "'mothw': MOTHW, 'mothd': MOTHD, 'mothb': MOTHB, 'tape': TAPE, 'arrow': ARROW, 'tw': TW, 'pigb': PIGB,")
rx(r"BUBS = \{[^\n]*\}\n", "BUBS = {'bWI': 'HMMM'}\n")
cut("# ================= HYBRID SHORT 1: THE CREEPER", "# ---------------------------------------------------------------- timings", open('bug_shots.py').read() + "\n")
open('mc_bug.py', 'w').write(s); print('mc_bug.py written', len(s.splitlines()))
