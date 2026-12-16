#!/usr/bin/env python3
"""Original Minecraft-format (64x64) skin generator. Writes skins/*.png, roster.json, roster.png"""
import json, os, random
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skins")
os.makedirs(OUT, exist_ok=True)

def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

SKIN = dict(light=hx('f0c8a0'), peach=hx('e8b88c'), tan=hx('c68e5c'), brown=hx('9c6b43'),
            dark=hx('6b4328'), pale=hx('f7ddc8'), olive=hx('b98d62'))
HAIR = dict(black=hx('1c1a1f'), brown=hx('5a3a22'), dbrown=hx('3a2616'), blond=hx('e0c068'),
            ginger=hx('b8501e'), grey=hx('9a9a9f'), white=hx('e8e8ec'), pink=hx('e86aa8'),
            blue=hx('3a6ee0'), green=hx('3ab05a'), purple=hx('8a4ad8'), teal=hx('2ab0b0'))
CLOTH = dict(red=hx('d83232'), blue=hx('2f6fe0'), green=hx('2fa84f'), yellow=hx('f2c230'),
             orange=hx('f08a24'), purple=hx('8e45d0'), pink=hx('f06aa8'), teal=hx('22b5b0'),
             white=hx('f2f2f2'), black=hx('26262c'), grey=hx('7a7a84'), navy=hx('23306a'),
             brown=hx('7a4a2a'), lime=hx('8ee03a'), cyan=hx('36c8f0'), maroon=hx('7a1f2a'))

class Skin:
    def __init__(s, seed, slim=False):
        s.a = np.zeros((64, 64, 4), np.uint8); s.rng = random.Random(seed); s.slim = slim
    def px(s, x, y, c, a=255):
        if 0 <= x < 64 and 0 <= y < 64: s.a[y, x] = (*c, a)
    def rect(s, x, y, w, h, c, noise=0, a=255):
        for j in range(h):
            for i in range(w):
                cc = c
                if noise:
                    d = s.rng.randint(-noise, noise); cc = tuple(max(0, min(255, v + d)) for v in c)
                s.px(x + i, y + j, cc, a)
    def box(s, x, y, w, h, d, c, noise=4, layer=False):
        """paint all 6 faces of a box whose UV origin is (x,y): faces per Minecraft layout."""
        s.rect(x + d, y, w, d, c, noise)            # top
        s.rect(x + d + w, y, w, d, c, noise)        # bottom
        s.rect(x, y + d, d, h, c, noise)            # right
        s.rect(x + d, y + d, w, h, c, noise)        # front
        s.rect(x + d + w, y + d, d, h, c, noise)    # left
        s.rect(x + 2 * d + w, y + d, w, h, c, noise)  # back

def clamp(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def make(spec, seed):
    S = Skin(seed, slim=spec.get('slim', False))
    skin = SKIN[spec['skin']]; hair = HAIR[spec['hair']]; shirt = CLOTH[spec['shirt']]
    pants = CLOTH[spec['pants']]; shoes = CLOTH[spec.get('shoes', 'black')]
    sleeve = spec.get('sleeve', 'short'); aw = 3 if S.slim else 4
    style = spec.get('style', 'plain'); acc2 = CLOTH[spec.get('acc', 'white')]
    eye = hx(spec.get('eye', '3a4fd0'))
    # ---- head (0,0) 8x8x8
    S.box(0, 0, 8, 8, 8, skin, 5)
    hs = spec.get('hairstyle', 'short')
    if hs != 'bald':
        S.rect(8, 0, 8, 8, hair, 8)                       # top
        S.rect(24, 8, 8, 8, hair, 8)                      # back
        sideh = {'short': 3, 'spiky': 3, 'bob': 6, 'long': 8, 'ponytail': 4, 'buzz': 2, 'afro': 3}[hs]
        S.rect(0, 8, 8, sideh, hair, 8); S.rect(16, 8, 8, sideh, hair, 8)
        if hs in ('long', 'bob'): S.rect(24, 8, 8, 8 if hs == 'long' else 6, hair, 8)
        fr = {'short': 2, 'spiky': 2, 'bob': 3, 'long': 3, 'ponytail': 2, 'buzz': 1, 'afro': 2}[hs]
        S.rect(8, 8, 8, fr, hair, 8)
        if hs == 'spiky':
            for x in (9, 11, 13, 15): S.px(x, 8 + 2, hair)
        if hs in ('bob', 'long'):
            S.rect(8, 8, 2, 7 if hs == 'long' else 5, hair, 8); S.rect(14, 8, 2, 7 if hs == 'long' else 5, hair, 8)
    # face (front at 8,8): eyes row 4, brows row 3, mouth row 6
    fx, fy = 8, 8
    for xs in ((1, 2), (5, 6)):
        S.px(fx + xs[0], fy + 4, (255, 255, 255) if xs[0] == 1 else eye)
        S.px(fx + xs[1], fy + 4, eye if xs[0] == 1 else (255, 255, 255))
    if spec.get('brows', True) and hs != 'bald':
        for x in (1, 2, 5, 6): S.px(fx + x, fy + 3, clamp(hair, .8))
    mouth = hx(spec.get('mouth', 'b4595a'))
    for x in (3, 4): S.px(fx + x, fy + 6, mouth)
    if spec.get('smile'): S.px(fx + 2, fy + 5, clamp(mouth, 1.0)); S.px(fx + 5, fy + 5, clamp(mouth, 1.0))
    if spec.get('freckles'):
        for x, y in ((1, 5), (2, 5), (5, 5), (6, 5)): S.px(fx + x, fy + y, clamp(skin, .8))
    if spec.get('blush'):
        for x in (1, 6): S.px(fx + x, fy + 5, (240, 140, 140))
    if spec.get('beard'):
        bc = HAIR[spec['beard']]
        for x in range(1, 7): S.px(fx + x, fy + 7, bc)
        for x in (1, 2, 5, 6): S.px(fx + x, fy + 6, bc)
        S.px(fx + 0, fy + 6, bc); S.px(fx + 7, fy + 6, bc)
    if spec.get('stache'):
        sc = HAIR[spec['stache']]
        for x in (2, 3, 4, 5): S.px(fx + x, fy + 5, sc)
    # ---- hat layer (32,0): accessories
    acc = spec.get('hat')
    if acc == 'cap':
        c = CLOTH[spec.get('hatc', 'red')]
        S.box(32, 0, 8, 8, 8, (0, 0, 0), 0); S.a[0:16, 32:64, 3] = 0
        S.rect(40, 0, 8, 8, c); S.rect(32, 8, 8, 3, c); S.rect(48, 8, 8, 3, c); S.rect(56, 8, 8, 3, c)
        S.rect(40, 8, 8, 2, c); S.rect(40, 10, 8, 1, clamp(c, .8))
    elif acc == 'beanie':
        c = CLOTH[spec.get('hatc', 'blue')]
        S.rect(40, 0, 8, 8, c); S.rect(32, 8, 8, 4, c); S.rect(40, 8, 8, 3, c); S.rect(48, 8, 8, 4, c); S.rect(56, 8, 8, 4, c)
        S.rect(40, 10, 8, 1, clamp(c, .75)); S.rect(32, 11, 8, 1, clamp(c, .75)); S.rect(48, 11, 8, 1, clamp(c, .75)); S.rect(56, 11, 8, 1, clamp(c, .75))
    elif acc == 'tophat':
        c = CLOTH['black']; S.rect(40, 0, 8, 8, c); S.rect(32, 8, 8, 2, c); S.rect(40, 8, 8, 2, c); S.rect(48, 8, 8, 2, c); S.rect(56, 8, 8, 2, c)
        S.rect(40, 9, 8, 1, CLOTH['red'])
    elif acc == 'crown':
        c = hx('f6c520'); S.rect(32, 8, 8, 1, c); S.rect(40, 8, 8, 1, c); S.rect(48, 8, 8, 1, c); S.rect(56, 8, 8, 1, c)
        for x in (40, 42, 44, 46): S.px(x, 8 - 0, (0, 0, 0), 0)
        S.rect(40, 0, 8, 8, c, 6)
    elif acc == 'band':
        c = CLOTH[spec.get('hatc', 'red')]
        for x0 in (32, 40, 48, 56): S.rect(x0, 9, 8, 1, c)
    if spec.get('glasses'):
        g = CLOTH['black']
        for x in range(0, 8): S.px(40 + x, 12, g)       # frame row on hat-layer front (front is at x=40..47, y=8..15)
        S.a[12, 40:48] = (*g, 255)
        for xs in ((1, 2), (5, 6)):
            pass
    # ---- body (16,16) 8x12x4
    S.box(16, 16, 8, 12, 4, shirt, 5)
    bx, by = 20, 20  # front
    if style == 'stripe':
        S.rect(bx, by + 4, 8, 2, acc2);
    elif style == 'hoodie':
        S.rect(bx + 2, by + 7, 4, 3, clamp(shirt, .85)); S.px(bx + 3, by, acc2); S.px(bx + 4, by, acc2); S.px(bx + 3, by + 1, acc2); S.px(bx + 4, by + 1, acc2)
        S.rect(bx, by, 8, 1, clamp(shirt, .8))
    elif style == 'jacket':
        S.rect(bx + 3, by, 2, 3, skin); S.rect(bx + 3, by + 3, 2, 9, acc2); S.rect(bx, by, 3, 1, clamp(shirt, 1.15)); S.rect(bx + 5, by, 3, 1, clamp(shirt, 1.15))
    elif style == 'suit':
        S.rect(bx + 3, by, 2, 12, (240, 240, 240)); S.rect(bx + 3, by + 1, 2, 7, acc2)
        S.px(bx + 3, by, (240, 240, 240)); S.rect(bx, by, 3, 4, clamp(shirt, 1.1)); S.rect(bx + 5, by, 3, 4, clamp(shirt, 1.1))
    elif style == 'overalls':
        S.rect(bx + 1, by, 1, 12, acc2); S.rect(bx + 6, by, 1, 12, acc2); S.rect(bx + 1, by + 6, 6, 6, acc2)
        S.rect(bx + 3, by + 8, 2, 2, clamp(acc2, .8))
    elif style == 'apron':
        S.rect(bx + 1, by + 3, 6, 9, (235, 235, 235)); S.rect(bx + 3, by + 6, 2, 2, (210, 210, 210))
    elif style == 'star':
        for x, y in ((3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (5, 5), (3, 6), (4, 6)): S.px(bx + x, by + y, acc2)
    elif style == 'sash':
        for i in range(8): S.px(bx + i, by + 1 + i, acc2); S.px(bx + i, by + 2 + i, acc2)
    # ---- arms: right arm (40,16), left arm (32,48)
    def arm(ox, oy):
        S.box(ox, oy, aw, 12, 4, skin, 5)
        L = {'short': 4, 'long': 10, 'none': 0}[sleeve]
        # shoulders and sleeves on all side faces: top
        S.rect(ox + 4, oy, aw, 4, shirt, 4)
        for fx2, fw in ((ox, 4), (ox + 4, aw), (ox + 4 + aw, 4), (ox + 8 + aw, aw)):
            if L: S.rect(fx2, oy + 4, fw, L, shirt, 4)
    arm(40, 16); arm(32, 48)
    # ---- legs: right (0,16), left (16,48)
    def leg(ox, oy):
        S.box(ox, oy, 4, 12, 4, pants, 5)
        S.rect(ox, oy + 4 + 10, 4, 2, shoes, 4); S.rect(ox + 4, oy + 14, 4, 2, shoes, 4); S.rect(ox + 8, oy + 14, 4, 2, shoes, 4); S.rect(ox + 12, oy + 14, 4, 2, shoes, 4)
        S.rect(ox + 4, oy, 4, 4, pants, 4)  # top
        S.rect(ox + 8, oy, 4, 4, shoes, 4)  # bottom (sole)
        if spec.get('shorts'):
            for fx2 in (ox, ox + 4, ox + 8, ox + 12): S.rect(fx2, oy + 10, 4, 4, skin, 4)
            for fx2 in (ox, ox + 4, ox + 8, ox + 12): S.rect(fx2, oy + 14, 4, 2, shoes, 4)
    leg(0, 16); leg(16, 48)
    return S.a

# 36 original skins (name, spec)
ROSTER = [
 ("Milo",   dict(skin='light', hair='brown', hairstyle='short', shirt='orange', pants='navy', style='hoodie', sleeve='long', acc='white')),
 ("Nora",   dict(skin='peach', hair='ginger', hairstyle='long', shirt='teal', pants='grey', slim=True, sleeve='short', freckles=True, smile=True)),
 ("Mayor Pea", dict(skin='pale', hair='grey', hairstyle='buzz', shirt='navy', pants='navy', style='suit', sleeve='long', acc='red', stache='grey', hat='tophat', shoes='black', eye='203040')),
 ("Ms. Chalk", dict(skin='tan', hair='black', hairstyle='bob', shirt='maroon', pants='black', slim=True, sleeve='long', glasses=True, style='jacket', acc='white')),
 ("Dash",   dict(skin='brown', hair='black', hairstyle='spiky', shirt='yellow', pants='blue', style='stripe', acc='black', sleeve='short')),
 ("Piper",  dict(skin='light', hair='blond', hairstyle='ponytail', shirt='pink', pants='white', slim=True, hat='band', hatc='purple', smile=True, blush=True)),
 ("Gus",    dict(skin='olive', hair='dbrown', hairstyle='short', shirt='green', pants='brown', style='overalls', acc='navy', sleeve='long', beard='dbrown')),
 ("Juno",   dict(skin='dark', hair='black', hairstyle='afro', shirt='purple', pants='black', style='star', acc='yellow', slim=True, smile=True)),
 ("Biff",   dict(skin='peach', hair='blond', hairstyle='buzz', shirt='red', pants='black', style='stripe', acc='white', sleeve='short', hat='cap', hatc='blue')),
 ("Wren",   dict(skin='pale', hair='teal', hairstyle='bob', shirt='black', pants='grey', slim=True, style='hoodie', sleeve='long', acc='grey', eye='20a080')),
 ("Otis",   dict(skin='tan', hair='grey', hairstyle='bald', shirt='brown', pants='navy', style='apron', sleeve='short', stache='white')),
 ("Ziggy",  dict(skin='light', hair='pink', hairstyle='spiky', shirt='lime', pants='purple', style='star', acc='black', sleeve='short', smile=True)),
 ("Hank",   dict(skin='brown', hair='dbrown', hairstyle='short', shirt='grey', pants='blue', sleeve='long', beard='black', hat='beanie', hatc='red')),
 ("Lila",   dict(skin='olive', hair='brown', hairstyle='long', shirt='cyan', pants='white', slim=True, sleeve='short', blush=True, hat='band', hatc='yellow')),
 ("Rocco",  dict(skin='peach', hair='ginger', hairstyle='short', shirt='blue', pants='navy', sleeve='short', freckles=True, style='stripe', acc='white', shorts=True)),
 ("Sage",   dict(skin='dark', hair='white', hairstyle='buzz', shirt='green', pants='black', style='jacket', acc='black', sleeve='long', glasses=True)),
 ("Tilly",  dict(skin='light', hair='purple', hairstyle='ponytail', shirt='yellow', pants='teal', slim=True, style='star', acc='orange', smile=True)),
 ("Bram",   dict(skin='tan', hair='black', hairstyle='short', shirt='maroon', pants='brown', style='plain', sleeve='long', stache='black')),
 ("Cleo",   dict(skin='brown', hair='black', hairstyle='long', shirt='orange', pants='white', slim=True, hat='crown', smile=True)),
 ("Finn",   dict(skin='pale', hair='blond', hairstyle='spiky', shirt='teal', pants='grey', hat='cap', hatc='black', sleeve='short')),
 ("Marge",  dict(skin='peach', hair='white', hairstyle='bob', shirt='pink', pants='navy', slim=True, style='apron', sleeve='short', glasses=True)),
 ("Kofi",   dict(skin='dark', hair='black', hairstyle='buzz', shirt='red', pants='green', style='stripe', acc='yellow', sleeve='short', smile=True)),
 ("Ivy",    dict(skin='light', hair='green', hairstyle='bob', shirt='white', pants='black', slim=True, sleeve='long', style='sash', acc='lime')),
 ("Pablo",  dict(skin='olive', hair='dbrown', hairstyle='short', shirt='yellow', pants='blue', style='overalls', acc='red', sleeve='short', hat='cap', hatc='green')),
 ("Rhea",   dict(skin='tan', hair='blue', hairstyle='ponytail', shirt='navy', pants='black', slim=True, style='hoodie', sleeve='long', acc='cyan')),
 ("Dex",    dict(skin='peach', hair='brown', hairstyle='spiky', shirt='purple', pants='grey', glasses=True, sleeve='short', style='stripe', acc='lime')),
 ("Mabel",  dict(skin='brown', hair='grey', hairstyle='bob', shirt='teal', pants='maroon', slim=True, sleeve='long', style='jacket', acc='white', glasses=True)),
 ("Theo",   dict(skin='light', hair='ginger', hairstyle='short', shirt='green', pants='navy', style='hoodie', sleeve='long', acc='white', beard='ginger')),
 ("Skye",   dict(skin='pale', hair='pink', hairstyle='long', shirt='cyan', pants='blue', slim=True, hat='band', hatc='white', smile=True, blush=True)),
 ("Moose",  dict(skin='tan', hair='black', hairstyle='buzz', shirt='black', pants='black', style='star', acc='red', sleeve='short', beard='black')),
 ("Pip",    dict(skin='olive', hair='blond', hairstyle='afro', shirt='lime', pants='orange', sleeve='short', freckles=True, smile=True)),
 ("Vera",   dict(skin='dark', hair='purple', hairstyle='bob', shirt='yellow', pants='white', slim=True, style='star', acc='purple', sleeve='short')),
 ("Ned",    dict(skin='pale', hair='brown', hairstyle='short', shirt='red', pants='brown', glasses=True, style='plain', sleeve='long', hat='beanie', hatc='green')),
 ("Dot",    dict(skin='peach', hair='black', hairstyle='ponytail', shirt='orange', pants='teal', slim=True, freckles=True, style='stripe', acc='white', sleeve='short')),
 ("Bo",     dict(skin='brown', hair='brown', hairstyle='spiky', shirt='blue', pants='yellow', style='hoodie', acc='navy', sleeve='long', smile=True)),
 ("Grandpa Wick", dict(skin='pale', hair='white', hairstyle='bald', shirt='grey', pants='brown', sleeve='long', beard='white', glasses=True, style='jacket', acc='black')),
]

def front_preview(img, scale=6):
    """flat front view for contact sheets (head+hat, body, arms, legs)."""
    im = Image.fromarray(img, 'RGBA'); W = 16; H = 32
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def paste(box, pos):
        cv.alpha_composite(im.crop(box), pos)
    paste((8, 8, 16, 16), (4, 0)); paste((40, 8, 48, 16), (4, 0))
    paste((20, 20, 28, 32), (4, 8))
    paste((44, 20, 48, 32), (0, 8)); paste((36, 52, 40, 64), (12, 8))
    paste((4, 20, 8, 32), (4, 20)); paste((20, 52, 24, 64), (8, 20))
    return cv.resize((W * scale, H * scale), Image.NEAREST)

if __name__ == "__main__":
    roster = []
    for i, (name, spec) in enumerate(ROSTER):
        arr = make(spec, 1000 + i)
        fn = f"{i:02d}_{name.lower().replace(' ', '_').replace('.', '')}.png"
        Image.fromarray(arr, 'RGBA').save(os.path.join(OUT, fn))
        roster.append(dict(id=i, name=name, file=fn, slim=bool(spec.get('slim')), source='generated'))
    # official defaults
    off = os.path.join(os.path.dirname(OUT), 'skins_off')
    for n in ('steve', 'alex', 'zuri', 'sunny', 'noor', 'makena', 'kai', 'efe', 'ari'):
        slim = n in ('alex', 'sunny', 'noor', 'makena', 'kai', 'efe', 'ari', 'zuri') and False
        src = os.path.join(off, f"{n}_wide.png")
        if os.path.exists(src):
            Image.open(src).convert('RGBA').save(os.path.join(OUT, f"off_{n}.png"))
            roster.append(dict(id=len(roster), name=n.capitalize(), file=f"off_{n}.png", slim=(n == 'alex'), source='mojang-default'))
    json.dump(roster, open(os.path.join(os.path.dirname(OUT), 'roster.json'), 'w'), indent=1)
    # contact sheet
    cols = 12; sc = 5; cw, ch = 16 * sc + 8, 32 * sc + 8
    rows = (len(roster) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cw, rows * ch), (120, 190, 255, 255))
    for k, r in enumerate(roster):
        a = np.array(Image.open(os.path.join(OUT, r['file'])).convert('RGBA'))
        sheet.alpha_composite(front_preview(a, sc), ((k % cols) * cw + 4, (k // cols) * ch + 4))
    sheet.convert('RGB').save(os.path.join(os.path.dirname(OUT), 'roster.png'))
    print(len(roster), 'skins')
