import cv2, glob, numpy as np
from PIL import Image, ImageDraw
rows = {}
for f in sorted(glob.glob('*.webm')):
    n = f[:2]; cap = cv2.VideoCapture(f); fps = cap.get(5) or 30; N = int(cap.get(7))
    if N <= 0: continue
    want = [int(N*(k+.5)/12) for k in range(12)]; got = {}; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i in want: got[i] = cv2.resize(fr, (108,192))
        i += 1
        if i > want[-1]: break
    if not got: continue
    im = Image.new('RGB', (108*12, 192))
    for j, k in enumerate(sorted(got)):
        im.paste(Image.fromarray(cv2.cvtColor(got[k], cv2.COLOR_BGR2RGB)), (j*108, 0))
        ImageDraw.Draw(im).text((j*108+3, 3), f'{k/fps:.0f}s', fill=(255,255,0))
    rows[n] = im
ks = sorted(rows)
for g in range(0, len(ks), 4):
    sub = ks[g:g+4]; out = Image.new('RGB', (108*12, 196*len(sub)))
    for r, n in enumerate(sub):
        out.paste(rows[n], (0, r*196)); ImageDraw.Draw(out).text((3, r*196+180), n, fill=(0,255,0))
    out.save(f'out/mos_{sub[0]}_{sub[-1]}.jpg', quality=70)
print(ks)
