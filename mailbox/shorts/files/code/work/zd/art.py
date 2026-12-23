import cv2, numpy as np, glob, json, colorsys
from PIL import Image, ImageDraw
res = {}; sw = Image.new('RGB', (1200, 30*34), (20,20,20)); dr = ImageDraw.Draw(sw)
for f in sorted(glob.glob('*.webm')):
    n = f[:2]; cap = cv2.VideoCapture(f); fps = cap.get(5) or 30; N = int(cap.get(7))
    pal = []; cent = []; fill = []; bal = []; satm = []; vals = []; capy = []; bgh = []; edge = []
    for k in range(0, N, int(fps/2)):
        cap.set(1, k); ok, fr = cap.read()
        if not ok: continue
        fr = cv2.resize(fr, (90, 160)); hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV).astype(float)
        pal.append(fr.reshape(-1,3)); satm.append(hsv[...,1].mean()/255); vals.append(hsv[...,2].mean()/255)
        # background colour = median of the border; subject mask = pixels far from it
        b = np.concatenate([fr[:8].reshape(-1,3), fr[-8:].reshape(-1,3), fr[:, :6].reshape(-1,3), fr[:, -6:].reshape(-1,3)])
        bgc = np.median(b, 0); dist = np.linalg.norm(fr.astype(float)-bgc, axis=2)
        m = dist > 55; fill.append(m.mean())
        if m.sum() > 30:
            ys, xs = np.nonzero(m); cent.append((xs.mean()/90, ys.mean()/160))
            L = (m.sum(0)[:45].sum()+1e-9); R = m.sum(0)[45:].sum()+1e-9; bal.append((L-R)/(L+R))
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); edge.append(cv2.Canny(g, 80, 160).mean()/255)
        # bottom caption band: bright-white low-sat pixels in lower third
        low = hsv[100:140]; wm = ((low[...,1] < 40) & (low[...,2] > 230)).mean(); capy.append(wm)
        bgh.append(colorsys.rgb_to_hsv(*(bgc[::-1]/255))[0])
    if not pal: print(n, 'UNDECODABLE'); continue
    allp = np.concatenate(pal).astype(np.float32)
    idx = np.random.RandomState(1).choice(len(allp), min(40000, len(allp)), replace=False)
    _, lab, ctr = cv2.kmeans(allp[idx], 6, None, (cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER, 20, .5), 2, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=6); order = np.argsort(-cnt)
    cols = [(tuple(int(v) for v in ctr[i][::-1]), round(cnt[i]/cnt.sum(),2)) for i in order]
    c = np.array(cent)
    res[n] = dict(palette=[('#%02x%02x%02x' % c_, p) for c_, p in cols], sat=round(float(np.mean(satm)),2), val=round(float(np.mean(vals)),2),
        subj_fill=round(float(np.mean(fill)),2), cx=round(float(c[:,0].mean()),2), cy=round(float(c[:,1].mean()),2), cx_sd=round(float(c[:,0].std()),2), cy_sd=round(float(c[:,1].std()),2),
        lr_balance=round(float(np.mean(bal)),2), edge=round(float(np.mean(edge)),3), cap_present=round(float(np.mean(np.array(capy)>0.01)),2), bg_hue=round(float(np.median(bgh))*360))
    y0 = (int(n)-1)*34; dr.text((4, y0+10), n, fill=(255,255,0)); x = 40
    for (r,g,b), p in cols:
        w = int(900*p)+6; dr.rectangle([x, y0+2, x+w, y0+30], fill=(r,g,b)); x += w+2
    dr.text((x+8, y0+10), f"sat{res[n]['sat']} val{res[n]['val']} fill{res[n]['subj_fill']} c({res[n]['cx']},{res[n]['cy']})", fill=(230,230,230))
    print(n, res[n]['palette'][:4], 'sat', res[n]['sat'], 'val', res[n]['val'], 'fill', res[n]['subj_fill'], 'cx,cy', res[n]['cx'], res[n]['cy'], 'bal', res[n]['lr_balance'], 'bgH', res[n]['bg_hue'])
sw.save('out/palettes.png'); json.dump(res, open('out/art.json','w'), default=float)
import statistics as s
print('MEAN sat', round(s.mean(v['sat'] for v in res.values()),2), 'val', round(s.mean(v['val'] for v in res.values()),2), 'fill', round(s.mean(v['subj_fill'] for v in res.values()),2), 'cx', round(s.mean(v['cx'] for v in res.values()),2), 'cy', round(s.mean(v['cy'] for v in res.values()),2), 'cx_sd', round(s.mean(v['cx_sd'] for v in res.values()),2), 'cy_sd', round(s.mean(v['cy_sd'] for v in res.values()),2), 'edge', round(s.mean(v['edge'] for v in res.values()),3))
