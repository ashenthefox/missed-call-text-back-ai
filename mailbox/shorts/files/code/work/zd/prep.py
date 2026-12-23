import subprocess, sys, os, json, numpy as np, cv2, glob
from PIL import Image, ImageDraw
n = sys.argv[1]; f = glob.glob(f'in/{n}-*.webm')[0]
cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 30; N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
dur = N/fps
# motion analysis at 96x170, every frame
prev = None; rows = []; thumbs = {}
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(fr, (96,170)), cv2.COLOR_BGR2GRAY)
    t = i/fps
    if i % int(round(fps/4)) == 0: thumbs[round(t,2)] = cv2.resize(fr, (108,192))
    if prev is not None:
        fl = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 2, 9, 2, 5, 1.1, 0)
        h, w = g.shape; ys, xs = np.mgrid[0:h,0:w]
        cx, cy = xs - w/2, ys - h/2
        mag = np.hypot(fl[...,0], fl[...,1]).mean()
        r2 = cx**2+cy**2+1
        div = ((fl[...,0]*cx + fl[...,1]*cy)/np.sqrt(r2)).mean()   # + = zoom in
        shake = np.abs(fl[...,0].mean()) + np.abs(fl[...,1].mean())
        diff = np.abs(g.astype(float)-prev).mean()
        rows.append((t, mag, div, shake, diff))
    prev = g; i += 1
rows = np.array(rows)
# events
ev = []
for k in range(len(rows)):
    t, mag, div, sh, df = rows[k]
    if df > 38: ev.append((round(t,2), 'CUT', round(df,0)))
    elif mag > 2.2 and sh > 1.6: ev.append((round(t,2), 'WHIP/PAN', round(mag,1)))
# zoom segments: smoothed divergence
d = np.convolve(rows[:,2], np.ones(6)/6, 'same')
zs = []
inz = None
for k,v in enumerate(d):
    if v > 0.35 and inz is None: inz = k
    if v <= 0.2 and inz is not None:
        if k-inz > 5: zs.append((round(rows[inz,0],1), round(rows[k,0],1), round(d[inz:k].max(),2)))
        inz = None
zo = []; inz=None
for k,v in enumerate(d):
    if v < -0.35 and inz is None: inz = k
    if v >= -0.2 and inz is not None:
        if k-inz > 5: zo.append((round(rows[inz,0],1), round(rows[k,0],1)))
        inz = None
# shake: high-frequency jitter = sign flips of mean flow
fx = rows[:,3]; shk = []
win = 8
for k in range(0, len(fx)-win, 3):
    seg = fx[k:k+win]
    if seg.mean() > 1.1 and seg.std() < 1.0 and rows[k:k+win,1].mean() < 6: shk.append(round(rows[k,0],1))
shk = sorted(set(round(x) for x in shk))
# sheets
ts = sorted(thumbs)
hook = [t for t in ts if t <= 3.0][:13]
def sheet(keys, cols, path, lab=True):
    r = (len(keys)+cols-1)//cols; im = Image.new('RGB',(108*cols,192*r))
    for j,t in enumerate(keys):
        im.paste(Image.fromarray(cv2.cvtColor(thumbs[t], cv2.COLOR_BGR2RGB)), ((j%cols)*108,(j//cols)*192))
        ImageDraw.Draw(im).text(((j%cols)*108+3,(j//cols)*192+3), f'{t:.1f}', fill=(255,255,0))
    im.save(path, quality=72)
sheet(hook, 7, f'out/{n}_hook.jpg')
sec = [t for t in ts if abs(t-round(t)) < .01 and t > 3][:40]
sheet(sec, 10, f'out/{n}_body.jpg')
json.dump(dict(dur=round(dur,1), cuts=[e for e in ev if e[1]=='CUT'], whips=[e for e in ev if e[1]!='CUT'][:20], zoom_in=zs, zoom_out=zo, shake_secs=shk), open(f'out/{n}_motion.json','w'))
print(n, 'dur', round(dur,1), 'cuts', len([e for e in ev if e[1]=='CUT']), 'zoomin', zs, 'zoomout', zo, 'shake', shk[:12], 'whips', [e[0] for e in ev if e[1]!='CUT'][:8])
