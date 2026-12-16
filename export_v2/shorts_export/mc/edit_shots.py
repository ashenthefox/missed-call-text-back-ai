p = open('poop_shots.py').read()
def rp(a, b):
    global p
    assert a in p, a[:70]; p = p.replace(a, b, 1)
HELP = '''def poopfx(x, y, z, ct, sc=1.0, idx=0, yaw=0, stink=True, flies=True):
    out = [('poop', idx, (x, y, z), 1, sc, yaw)]
    if stink: out += [('stink', i, (x + .3 * sc * math.sin(ct * 3 + i * 1.3), y + .1 * sc * math.cos(i * 2.1), z + 1.0 * sc + ((ct * .7 + i * .13) % 1.0) * 1.7 * sc), 1, sc * (1.2 - ((ct * .7 + i * .13) % 1.0) * .8)) for i in range(8)]
    if flies: out += [('fly', i, (x + math.cos(ct * 9 + i * 2.1) * .7 * sc, y + math.sin(ct * 9 + i * 2.1) * .7 * sc, z + 1.0 * sc + .2 * sc * math.sin(ct * 13 + i)), 1, sc) for i in range(5)]
    return out
def stinkfx(x, y, z, ct, n=10, sc=1.0):
    return [('stink', i, (x + math.sin(ct * 2.5 + i * 1.7) * .9 * sc, y + math.cos(ct * 2.1 + i * 2.3) * .5 * sc, z + ((ct * .6 + i * .11) % 1.0) * 1.8), 1, sc * (1.3 - ((ct * .6 + i * .11) % 1.0))) for i in range(n)]
def eyesfx(ct, x=14.5, y=-13.0): return [('geyes', 0, (x, y, .14), 1, 1.0 + .06 * math.sin(ct * 6))]
'''
rp("\nshot('hook'", "\n" + HELP + "\nshot('hook'")
# they cam1: sewer grate with eyes
rp("K((14, -7.5, .5), (14, -14, .3), 30, 'in', .04, shake=.09)", "K((14.5, -9.8, .75), (14.5, -13, .1), 30, 'in', .05, shake=.07)")
rp("fx=lambda lt, dur, k, ct: dustfx(14, -13, ct, 8, 1.2) if k == 1 else [])", "fx=lambda lt, dur, k, ct: (eyesfx(ct) + stinkfx(14.5, -13, .2, ct, 8) + dustfx(14.5, -13, ct, 6, 1.4)) if k == 1 else [])")
# broke: poop beside milo
rp("line_up([-6.5, -.8], .8, NPCS[4:6], 0, 'wide', 'stare'))\nshot('crowd'", "line_up([-6.5, -.8], .8, NPCS[4:6], 0, 'wide', 'stare'),\n     fx=lambda lt, dur, k, ct: poopfx(-2.0, -.55, 0, ct, 1.0, 0) if k == 1 else [])\nshot('crowd'")
# crowd: pile in the street
rp("fx=lambda lt, dur, k, ct: [('excl', 0, (9.5, .2, 2.2), 1, 1)] if k == 1 and ct > .3 else [])", "fx=lambda lt, dur, k, ct: poopfx(10.6, -.9, 0, ct, 1.15, 1) + ([('excl', 0, (9.5, .2, 2.2), 1, 1)] if k == 1 and ct > .3 else []))")
# school: stink around milo on cam2 and cam1
rp("[A('kofi', 129.8, 4.0, 0, 'point', cam=2, face='wide'), A('piper', 131.2, 4.0, 0, 'point', cam=2, face='wide')])", "[A('kofi', 129.8, 4.0, 0, 'point', cam=2, face='wide'), A('piper', 131.2, 4.0, 0, 'point', cam=2, face='wide')],\n     fx=lambda lt, dur, k, ct: stinkfx(131.2, 7.1, .6, ct, 10, 1.3) if k >= 1 else [])")
# omen: gurgle bubbles in bedroom
rp("[A('nora', 9.2, -2.6, 0, 'panic', cam=2, face='scared'), A('hank', 6.8, -2.2, 0, 'panic', cam=2, face='scared')], night=True)", "[A('nora', 9.2, -2.6, 0, 'panic', cam=2, face='scared'), A('hank', 6.8, -2.2, 0, 'panic', cam=2, face='scared')], night=True,\n     fx=lambda lt, dur, k, ct: stinkfx(102.5, 3.3, .2, ct, 14, 1.2) if k == 1 else (eyesfx(ct, 11.5, -3.3) if k == 2 else []))")
# new plop shot before fin
rp("shot('fin'", '''BIGP = (14.0, -12.2)
shot('plop', [K((24, -8, 5), (9, -15, 14), 28, 'in', .04, shake=.09), K((14, -23.5, 2.6), (14, -12.2, 3.4), 30, 'in', .05)],
     [G('gbelly', cam=0, face='red'), G('gbelly', cam=1, face='smile')] + [A(k, 5.5 + 2.2 * i, -19.5, 0, 'jump', cam=1, ph=i, face='smile') for i, k in enumerate(NPCS[:5])] + [A('milo', 18.5, -19.0, 0, 'jump', cam=1, face='smile')],
     fx=lambda lt, dur, k, ct: ([('stink', i, (9 + math.sin(ct * 14 + i) * 1.5, -15, 6 + i * .8), 1, 1.0) for i in range(5)] + dustfx(9, -15, ct, 6, 4.0) if k == 0 else poopfx(BIGP[0], BIGP[1], 0, ct, 6.5, 4) + FSPR(.4 + ct * .3, (BIGP[0], BIGP[1], 6))))
shot('fin\'''')
# fin: big poop present, giant carries on
rp("fx=lambda lt, dur, k, ct: FSPR(.5 + ct * .3, (9, -15, 3)))", "fx=lambda lt, dur, k, ct: FSPR(.5 + ct * .3, (9, -15, 3)) + poopfx(BIGP[0], BIGP[1], 0, ct, 6.5, 4))")
open('poop_shots.py', 'w').write(p)
