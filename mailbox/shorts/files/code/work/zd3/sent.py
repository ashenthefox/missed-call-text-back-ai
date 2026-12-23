import subprocess, sys, glob, json, numpy as np, cv2
from PIL import Image, ImageDraw
n = sys.argv[1]; f = glob.glob(f'in/{n}-*.webm')[0]
A = json.load(open(f'/home/claude/work/zd2/out/{n}_aud.json')); W = A['words']; dur = A['dur']
# sentences by terminal punctuation
sents = []; cur = []
for w in W:
    cur.append(w)
    if w[0].rstrip('"\')').endswith(('.', '?', '!')): sents.append(cur); cur = []
if cur: sents.append(cur)
# merge very short sentences (<1.2 s) into the next
m = []
for s in sents:
    if m and (m[-1][-1][2]-m[-1][0][1]) < 1.6: m[-1] += s
    else: m.append(s)
sents = m
FR = 30; CW, CH = 144, 256
raw = subprocess.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps={FR},scale={CW}:{CH}','-f','rawvideo','-pix_fmt','bgr24','-'], stdout=subprocess.PIPE)
fs = CW*CH*3; frames = []
while True:
    b = raw.stdout.read(fs)
    if len(b) < fs: break
    frames.append(np.frombuffer(b, np.uint8).reshape(CH, CW, 3).copy())
N = len(frames)
# per-frame metrics: zoom scale proxy (cumulative divergence), caption band change, flash
g = [cv2.cvtColor(cv2.resize(x, (72,128)), cv2.COLOR_BGR2GRAY) for x in frames]
h_, w_ = g[0].shape; ys, xs = np.mgrid[0:h_, 0:w_]; cx, cy = xs-w_/2, ys-h_/2; rr = np.sqrt(cx**2+cy**2)+1
div = np.zeros(N); mag = np.zeros(N); br = np.array([x.mean() for x in g])/255; capd = np.zeros(N); sharp = np.zeros(N)
for i in range(1, N):
    fl = cv2.calcOpticalFlowFarneback(g[i-1], g[i], None, .5, 2, 9, 2, 5, 1.1, 0)
    div[i] = ((fl[...,0]*cx+fl[...,1]*cy)/rr).mean(); mag[i] = np.hypot(fl[...,0], fl[...,1]).mean()
    a = cv2.cvtColor(frames[i][int(CH*.68):int(CH*.84)], cv2.COLOR_BGR2GRAY) > 225; b_ = cv2.cvtColor(frames[i-1][int(CH*.68):int(CH*.84)], cv2.COLOR_BGR2GRAY) > 225
    capd[i] = (a ^ b_).mean()
    sharp[i] = cv2.Laplacian(cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
# caption chunk changes: spikes in capd
th = capd.mean()+2.5*capd.std(); chg = [i/FR for i in range(2, N) if capd[i] > th and capd[i] >= capd[i-1] and capd[i] >= capd[min(N-1, i+1)]]
# transitions: flash (brightness jump) and blur (sharpness drop > 60%) 
trans = []
for i in range(2, N-2):
    if abs(br[i]-br[i-1]) > .25: trans.append((round(i/FR,2), 'FLASH/CUT', round(float(br[i]-br[i-1]),2)))
    elif sharp[i] < .35*np.median(sharp[max(0,i-10):i+10]) and mag[i] > 1.0: trans.append((round(i/FR,2), 'BLUR-WHIP', round(float(mag[i]),1)))
# punch zooms: cumulative zoom over 0.33 s windows
cz = np.cumsum(div); punches = []
i = 0
while i < N-10:
    d = cz[i+10]-cz[i]
    if d > 14: punches.append((round(i/FR,2), round(float(d),1))); i += 20
    else: i += 1
# per-sentence sheet
rows = []
for s in sents:
    t0, t1 = s[0][1], s[-1][2]; ts = [t0+.05, t0+(t1-t0)/3, t0+2*(t1-t0)/3, t1-.05]
    rows.append((s, [frames[min(N-1, int(t*FR))] for t in ts]))
per = 6; parts = (len(rows)+per-1)//per
for p in range(parts):
    sub = rows[p*per:(p+1)*per]; im = Image.new('RGB', (CW*4, CH*len(sub)))
    for r, (s, fr4) in enumerate(sub):
        for c, fr in enumerate(fr4): im.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), (c*CW, r*CH))
        ImageDraw.Draw(im).text((3, r*CH+3), f"S{p*per+r+1} {s[0][1]:.1f}-{s[-1][2]:.1f}s", fill=(255,255,0))
    im.save(f'sh/{n}_s{p+1}.jpg', quality=75)
sent_txt = [(round(s[0][1],1), round(s[-1][2],1), ' '.join(w[0] for w in s)) for s in sents]
# camera easing around punches: mag profile
prof = {}
for t, d in punches[:3]:
    k = int(t*FR); prof[t] = [round(float(x),1) for x in div[k:k+14]]
chunk = np.diff([0]+chg) if len(chg) > 1 else []
json.dump(dict(n=n, parts=parts, sents=sent_txt, caption_changes=[round(c,2) for c in chg], chunk_med=round(float(np.median(chunk)),2) if len(chunk) else None, trans=trans[:40], punches=punches, punch_profile=prof,
    bright_curve=[round(float(br[int(i*FR)]),2) for i in range(int(N/FR))]), open(f'sh/{n}_sent.json','w'))
print(n, 'sents', len(sents), 'parts', parts, 'capchg', len(chg), 'trans', len(trans), 'punches', len(punches), flush=True)
