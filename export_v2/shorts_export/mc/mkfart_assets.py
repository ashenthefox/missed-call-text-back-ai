import numpy as np, os, random
from PIL import Image
L = lambda p: Image.open(p).convert('RGBA')
def tint(im, rgb):
    a = np.array(im).astype(float); a[..., :3] = a[..., :3] * (np.array(rgb) / 255.0); return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
G = (176, 186, 78)
tint(L('blocks/grass_block_top.png'), G).save('tex/fgrass_top.png')
side = L('blocks/grass_block_side.png'); side.alpha_composite(tint(L('blocks/grass_block_side_overlay.png'), G)); side.save('tex/fgrass_side.png')
# lifted Ashen skin (same fox, readable): gamma 0.58 on RGB
a = np.array(L('skins/ashen_user.png')).astype(float); rgb = a[..., :3] / 255.0; a[..., :3] = 255 * rgb ** 0.58
Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA').save('skins/ashen_lit.png')
# creeper in player-skin layout
rng = random.Random(5); im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); px = im.load()
def green():
    v = rng.choice([(86, 164, 60), (70, 140, 48), (104, 182, 78), (58, 120, 42), (92, 170, 66)]); return v + (255,)
regions = [(0, 0, 32, 16), (16, 16, 40, 32), (40, 16, 56, 32), (32, 48, 48, 64), (16, 48, 32, 64), (0, 16, 16, 32), (0, 0, 64, 16), (16, 32, 40, 48), (48, 48, 64, 64), (32, 0, 64, 16)]
for (x0, y0, x1, y1) in regions:
    for x in range(x0, x1):
        for y in range(y0, y1): px[x, y] = green()
K = (12, 30, 10, 255)
for (x, y) in [(9, 10), (10, 10), (9, 11), (10, 11), (13, 10), (14, 10), (13, 11), (14, 11), (11, 12), (12, 12), (11, 13), (12, 13), (10, 13), (13, 13), (10, 14), (13, 14), (10, 15), (13, 15)]: px[x, y] = K
im.save('skins/creeper_skin.png'); print('assets ok')
