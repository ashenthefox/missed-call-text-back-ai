import subprocess, sys, glob, json, numpy as np, cv2, pytesseract
from PIL import Image, ImageDraw
n = sys.argv[1]; f = glob.glob(f'in/{n}-*.webm')[0]
W, H, FR = 216, 384, 15
raw = subprocess.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps={FR},scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'], stdout=subprocess.PIPE)
fs = W*H*3; frames = []
while True:
    b = raw.stdout.read(fs)
    if len(b) < fs: break
    frames.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
N = len(frames); dur = N/FR
hists = []; grays = []
for fr in frames:
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV); h = cv2.calcHist([hsv],[0,1,2],None,[8,4,4],[0,180,0,256,0,256]).ravel(); hists.append(h/h.sum())
    grays.append(cv2.cvtColor(cv2.resize(fr,(108,192)), cv2.COLOR_BGR2GRAY))
hd = np.array([0]+[0.5*np.abs(hists[i]-hists[i-1]).sum() for i in range(1,N)])
gd = np.array([0]+[np.abs(grays[i].astype(float)-grays[i-1]).mean() for i in range(1,N)])
cuts = [i for i in range(1,N) if hd[i] > 0.38 or gd[i] > 40]
# merge cuts <3 frames apart
cl = []
for c in cuts:
    if not cl or c-cl[-1] > 2: cl.append(c)
bounds = [0]+cl+[N]
# flow per frame
div = np.zeros(N); mag = np.zeros(N); tx = np.zeros(N); ty = np.zeros(N)
h_, w_ = grays[0].shape; ys, xs = np.mgrid[0:h_, 0:w_]; cx, cy = xs-w_/2, ys-h_/2; rr = np.sqrt(cx**2+cy**2)+1
for i in range(1,N):
    if i in cl: continue
    fl = cv2.calcOpticalFlowFarneback(grays[i-1], grays[i], None, .5, 2, 9, 2, 5, 1.1, 0)
    mag[i] = np.hypot(fl[...,0], fl[...,1]).mean(); div[i] = ((fl[...,0]*cx+fl[...,1]*cy)/rr).mean(); tx[i] = fl[...,0].mean(); ty[i] = fl[...,1].mean()
def lapv(g): return cv2.Laplacian(g, cv2.CV_64F).var()
shots = []
for a, b in zip(bounds[:-1], bounds[1:]):
    if b-a < 1: continue
    seg = slice(a, b); mid = frames[(a+b)//2]; g = cv2.cvtColor(mid, cv2.COLOR_BGR2GRAY)
    cen = g[int(H*.3):int(H*.7), int(W*.25):int(W*.75)]; per = np.concatenate([g[:int(H*.2)].ravel(), g[int(H*.8):].ravel()])
    hsv = cv2.cvtColor(mid, cv2.COLOR_BGR2HSV)
    bord = np.concatenate([mid[:10].reshape(-1,3), mid[-10:].reshape(-1,3), mid[:, :8].reshape(-1,3), mid[:, -8:].reshape(-1,3)]); bg = np.median(bord, 0)
    fill = (np.linalg.norm(mid.astype(float)-bg, axis=2) > 55).mean()
    d = float(div[seg].sum()); px = float(tx[seg].sum()); py = float(ty[seg].sum()); m = float(mag[seg].mean())
    kind = 'static' if m < .15 else ('push-in' if d > 0.5 and abs(d) > abs(px)/3 else 'pull-out' if d < -0.5 and abs(d) > abs(px)/3 else 'pan' if abs(px) > abs(py) else 'tilt')
    jit = float(np.abs(np.diff(tx[seg])).mean()+np.abs(np.diff(ty[seg])).mean()) if b-a > 3 else 0
    shots.append(dict(t0=round(a/FR,2), t1=round(b/FR,2), kind=kind, flow=round(m,2), zoom=round(d,1), pan=[round(px,1), round(py,1)], jitter=round(jit,2),
        bright=round(float(g.mean()/255),2), sat=round(float(hsv[...,1].mean()/255),2), hue=int(np.median(hsv[...,0])*2), fill=round(float(fill),2),
        sharp_c=round(lapv(cen),0), sharp_p=round(lapv(per.reshape(-1,1).astype(np.uint8)) if False else lapv(np.vstack([g[:int(H*.2)], g[int(H*.8):]])),0),
        vignette=round(float(g[:40].mean()/(g[int(H*.4):int(H*.6)].mean()+1)),2)))
# captions OCR (lower band) + overlay text (top band) every 4th frame
cap = []; ov = []
for i in range(0, N, 4):
    fr = frames[i]
    band = cv2.cvtColor(fr[int(H*.62):int(H*.88)], cv2.COLOR_BGR2GRAY)
    band = cv2.resize(band, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    _, th = cv2.threshold(band, 215, 255, cv2.THRESH_BINARY)
    t = pytesseract.image_to_string(255-th, config='--psm 7').strip()
    # caption vertical position: rows with many white pixels
    ys_ = np.where((th > 0).sum(1) > 6)[0]
    cap.append((round(i/FR,2), t, round((int(H*.62)+ys_.mean()/3)/H, 2) if len(ys_) else None))
    if i % 8 == 0:
        topb = cv2.cvtColor(fr[:int(H*.25)], cv2.COLOR_BGR2GRAY); topb = cv2.resize(topb, None, fx=2, fy=2); _, tt = cv2.threshold(topb, 215, 255, cv2.THRESH_BINARY)
        s = pytesseract.image_to_string(255-tt, config='--psm 6').strip()
        if len(s) > 3: ov.append((round(i/FR,2), s[:40]))
# keyframe sheet: first frame of each shot (max 42)
ks = shots if len(shots) <= 42 else shots[:: max(1, len(shots)//42)]
cols = 14; rows = (len(ks)+cols-1)//cols; im = Image.new('RGB', (108*cols, 192*rows))
for j, s in enumerate(ks):
    k = min(N-1, int(s['t0']*FR)+2); im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(frames[k], (108,192)), cv2.COLOR_BGR2RGB)), ((j%cols)*108, (j//cols)*192))
    ImageDraw.Draw(im).text(((j%cols)*108+3, (j//cols)*192+3), f"{s['t0']:.1f} {s['kind'][:4]}", fill=(255,255,0))
im.save(f'out/{n}_shots.jpg', quality=72)
json.dump(dict(dur=round(dur,1), nshots=len(shots), shots=shots, caps=cap, overlay=ov), open(f'out/{n}_vid.json','w'))
print(n, round(dur,1), 'shots', len(shots), flush=True)
