import os, numpy as np
from PIL import Image
import skingen
os.makedirs('tex', exist_ok=True)
L = lambda p: Image.open(p).convert('RGBA')
def tint(im, rgb):
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * (np.array(rgb) / 255.0); return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
B = 'blocks/'
G = (145, 189, 89); LF = (110, 170, 45)
tint(L(B + 'grass_block_top.png'), G).save('tex/grass_top.png')
side = L(B + 'grass_block_side.png'); ov = tint(L(B + 'grass_block_side_overlay.png'), G); side.alpha_composite(ov); side.save('tex/grass_side.png')
tint(L(B + 'oak_leaves.png'), LF).save('tex/leaves.png')
for f in os.listdir(B):
    if f.endswith('.png') and f not in ('grass_block_top.png', 'grass_block_side.png', 'oak_leaves.png'):
        L(B + f).save('tex/' + f)
# door faces on the top half
def face(kind):
    im = L(B + 'oak_door_top.png'); px = im.load(); K = (20, 16, 24, 255); W = (255, 255, 255, 255)
    def blk(x, y, w, h, c):
        for j in range(h):
            for i in range(w): px[x + i, y + j] = c
    if kind == 'scared':
        blk(3, 4, 4, 4, W); blk(9, 4, 4, 4, W); blk(4, 5, 2, 2, K); blk(10, 5, 2, 2, K); blk(6, 10, 4, 4, K)
    else:
        blk(3, 4, 3, 3, K); blk(10, 4, 3, 3, K)
        if kind == 'sad':
            blk(4, 11, 8, 1, K); blk(3, 12, 1, 1, K); blk(12, 12, 1, 1, K); blk(3, 3, 3, 1, K); 
        else:
            blk(4, 11, 8, 1, K); blk(3, 10, 1, 1, K); blk(12, 10, 1, 1, K)
            blk(4, 12, 8, 0, K)
    return im
for k in ('sad', 'happy', 'scared'): face(k).save(f'tex/door_top_{k}.png')
# legacy 64x32 -> 64x64 (mirror right limbs to left)
def legacy(path):
    im = L(path)
    if im.size == (64, 64): return im
    out = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); out.paste(im, (0, 0))
    def mir(box, dest):
        out.paste(im.crop(box).transpose(Image.FLIP_LEFT_RIGHT), dest)
    # right leg (0,16,16,32) -> left leg (16,48); right arm (40,16,56,32) -> left arm (32,48)
    # mirrored limb: side faces swap, so rebuild face by face
    def limb(ox, oy, dx, dy, w):
        d = 4
        fr = im.crop((ox + d, oy + d, ox + d + w, oy + d + 12)).transpose(Image.FLIP_LEFT_RIGHT)
        bk = im.crop((ox + 2 * d + w, oy + d, ox + 2 * d + 2 * w, oy + d + 12)).transpose(Image.FLIP_LEFT_RIGHT)
        rt = im.crop((ox, oy + d, ox + d, oy + d + 12)).transpose(Image.FLIP_LEFT_RIGHT)
        lf = im.crop((ox + d + w, oy + d, ox + 2 * d + w, oy + d + 12)).transpose(Image.FLIP_LEFT_RIGHT)
        tp = im.crop((ox + d, oy, ox + d + w, oy + d)).transpose(Image.FLIP_LEFT_RIGHT)
        bt = im.crop((ox + d + w, oy, ox + d + 2 * w, oy + d)).transpose(Image.FLIP_LEFT_RIGHT)
        out.paste(tp, (dx + d, dy)); out.paste(bt, (dx + d + w, dy)); out.paste(lf, (dx, dy + d)); out.paste(fr, (dx + d, dy + d)); out.paste(rt, (dx + d + w, dy + d)); out.paste(bk, (dx + 2 * d + w, dy + d))
    limb(0, 16, 16, 48, 4); limb(40, 16, 32, 48, 4)
    return out
legacy('mobs/skeleton.png').save('skins/off_skeleton.png'); legacy('mobs/zombie.png').save('skins/off_zombie.png')
# iron golem look-alike (original skin)
import json
spec = dict(skin='pale', hair='grey', hairstyle='bald', shirt='grey', pants='grey', shoes='grey', sleeve='long', eye='7a1010', brows=False, mouth='8a8a90')
a = skingen.make(spec, 77)
head = np.array([201, 201, 207, 255], np.uint8)
for (x0, y0, w, h) in ((0, 8, 8, 8), (8, 8, 8, 8), (16, 8, 8, 8), (24, 8, 8, 8), (8, 0, 8, 8), (16, 0, 8, 8)):
    for j in range(h):
        for i in range(w): a[y0 + j, x0 + i] = head if (i + j) % 7 else (185, 185, 192, 255)
for (x, y) in ((11, 13), (12, 13), (11, 14), (12, 14), (11, 15), (12, 15)): a[y, x] = (150, 105, 80, 255)   # big nose
for (x, y) in ((9, 12), (10, 12), (13, 12), (14, 12)): a[y, x] = (120, 18, 18, 255)
for (x, y) in ((22, 22), (23, 26), (25, 30), (21, 29), (44, 24), (45, 28), (46, 26)): a[y, x] = (70, 120, 60, 255)  # vines
Image.fromarray(a, 'RGBA').save('skins/off_irongolem.png')
r = json.load(open('roster.json'))
for n, f, s in (('Skeleton', 'off_skeleton.png', 'mojang-mob'), ('Zombie', 'off_zombie.png', 'mojang-mob'), ('Iron Golem', 'off_irongolem.png', 'generated')):
    r.append(dict(id=len(r), name=n, file=f, slim=False, source=s))
json.dump(r, open('roster.json', 'w'), indent=1); print(len(r), 'skins;', len(os.listdir('tex')), 'textures')
