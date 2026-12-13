"""frames 720x1280 -> 1080x1920, Gelo-style captions (white bold, black outline, 2-3 word chunks popped whole, ~1/3 with one coloured key word, centre y=0.777H of video area).
usage: sit_assemble.py <frames> <vo_dir> <audio.wav> <out.mp4> [max_frames]"""
import sys, os, re, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/work/mc'); import kfc_script as S
import cv2
fr, vo, aud, out = sys.argv[1:5]; MAXF = int(sys.argv[5]) if len(sys.argv) > 5 else None; FPS = 30; W, H = 1080, 1920
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
def font(sz):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
SIZE = int(os.environ.get('CAPSZ', 78)); F = font(SIZE); CY = int(.75 * H); OUTL = max(5, SIZE // 11)
COL = {'yellow': (255, 214, 10), 'red': (255, 59, 48), 'blue': (64, 156, 255), 'green': (52, 199, 89), 'purple': (191, 90, 242)}
KEY = {}
KEY = {k.lower(): v for k, v in KEY.items()}
# scripted words per line -> times from whisper words inside the line window
W_ = json.load(open(os.path.join(vo, 'words.json'))); T = {t['id']: t for t in json.load(open(os.path.join(vo, 'timings.json')))}
words = []
for lid, phr in S.SCRIPT:
    sw = ' '.join(phr).split(); a, b = T[lid]['start'] - .02, T[lid]['end'] + .02
    win = [w for w in W_ if a <= w['s'] < b]; ns, nw = len(sw), len(win)
    for i, w in enumerate(sw):
        j = min(nw - 1, round(i * (nw - 1) / max(1, ns - 1))) if nw else 0
        words.append(dict(w=w, s=win[j]['s'] if nw else T[lid]['start'], e=win[j]['e'] if nw else T[lid]['end'], lid=lid))
for i in range(len(words) - 1): words[i]['e'] = max(words[i]['s'] + .05, min(words[i]['e'], words[i + 1]['s']))
# chunk: 2-3 words, break after . , ? ; prefer 2
ch, cur = [], []
for w in words:
    cur.append(w); end = re.search(r'[.,?!]$', w['w'])
    if len(cur) >= 3 or end: ch.append(cur); cur = []
    if cur and w is words[-1]: ch.append(cur); cur = []
if cur: ch.append(cur)
# split chunks wider than 980 px at output size
_d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1))); _ch = []
for c in ch:
    tw = sum(_d0.textlength(w['w'] + ' ', font=F) for w in c)
    if tw > 980 and len(c) > 1: _ch += [c[:len(c) // 2 or 1], c[len(c) // 2 or 1:]]
    else: _ch.append(c)
ch = _ch
# colour ~ 40% of chunks: first keyword in chunk, else longest word every few chunks
colour = {}
for i, c in enumerate(ch):
    for k, w in enumerate(c):
        key = re.sub(r"[^a-z0-9'?.,]", '', w['w'].lower())
        if key in KEY or key.rstrip('.,?') in KEY:
            key = key if key in KEY else key.rstrip('.,?')
            colour[i] = (k, COL[KEY[key]]); break
STOP = {'the', 'a', 'an', 'and', 'on', 'in', 'of', 'to', 'at', 'he', 'i', 'was', 'it', 'is', 'were', 'they', 'then', 'one', 'with', 'for', 'that', 'my', 'every', 'there', 'are', 'no', 'had', 'his', 'her', 'said,', 'said'}
_cy = ['yellow', 'green', 'blue', 'red', 'purple']
for i, c in enumerate(ch):
    continue
    ws = [(len(re.sub(r'[^a-z]', '', w['w'].lower())), k) for k, w in enumerate(c) if re.sub(r"[^a-z']", '', w['w'].lower()) not in STOP]
    if ws: colour[i] = (max(ws)[1], COL[_cy[i % 5]])
times = []
for i, c in enumerate(ch):
    c0 = c[0]['s']; c1 = c[-1]['e'] + .15
    if i + 1 < len(ch) and ch[i + 1][0]['s'] - c1 < .45: c1 = ch[i + 1][0]['s']
    times.append((c0, c1))
HI = (255, 214, 10)
def draw(i, act):
    c = ch[i]; d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    wd = [d0.textlength(w['w'] + ' ', font=F) for w in c]; tw = int(sum(wd) - d0.textlength(' ', font=F))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tw) // 2
    for k, w in enumerate(c):
        fill = (255, 255, 255)
        d.text((x, CY), w['w'], font=F, fill=fill, anchor='lm', stroke_width=OUTL, stroke_fill=(0, 0, 0)); x += wd[k]
    return im
files = sorted({f[:7]: f for f in sorted(os.listdir(fr)) if f.startswith('f_')}.values()); n = len(files) if MAXF is None else min(MAXF, len(files))
assert files and int(files[n - 1][2:7]) == n - 1, 'missing frames'
print('chunks', len(ch), 'coloured', len(colour), 'frac %.2f' % (len(colour) / len(ch)), 'mean words %.2f' % (len(words) / len(ch)), 'chunks/s %.2f' % (len(ch) / (times[-1][1])))
def post(im):
    a = np.asarray(im.convert('RGB'))
    if os.environ.get('DENO', '1') == '1': a = cv2.fastNlMeansDenoisingColored(a, None, 5, 5, 5, 13)
    f = a.astype(np.float32) / 255
    br = np.clip(f - 0.72, 0, 1) * 1.9; sm = cv2.GaussianBlur(cv2.resize(br, (180, 320)), (0, 0), 5); bloom = cv2.resize(sm, (f.shape[1], f.shape[0]))
    f = 1 - (1 - f) * (1 - bloom * .55)
    f = np.clip(f * float(os.environ.get('EXPO', .83)), 0, 1); f = np.clip((f - .5) * 1.10 + .5, 0, 1); g = f.mean(2, keepdims=True); f = np.clip(g + (f - g) * float(os.environ.get('SAT', 1.55)), 0, 1)
    return Image.fromarray((f * 255 + .5).astype(np.uint8))
def opn(fn):
    pa = os.path.join(fr, fn)
    for q in (pa, pa[:-4] + '.jpg', pa[:-4] + '.png'):
        try: return Image.open(q)
        except FileNotFoundError: pass
    raise FileNotFoundError(pa)
cache = {}
p = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', aud,
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
STR = float(os.environ.get('STRETCH', '1')); nout = int(round(n * STR))
_sh = json.load(open('/home/claude/work/mc/shots_blink.json')); CUT = set()
for _s in _sh:
    for _c in _s['cuts']:
        k0 = int(round(_c * FPS)); CUT |= {k0 - 1, k0, k0 + 1}
_T = {x['line']: x for x in _sh}
FXS = {}
def _add(f, **k): FXS.setdefault(f, {}).update(k)
_p = int(round(_T['b1']['t0'] * FPS))                                  # pivot: whip blur + flash on the cut
for d_, b_ in zip(range(-3, 4), (8, 22, 48, 0, 36, 16, 6)): _add(_p + d_, blur=b_)
_add(_p, flash=.55)
for _ln, _ci in (('b5', 2), ('b6', 1)):                                # punch zoom on the reveal (tower top, $60M)
    _c0 = int(round(_T[_ln]['cuts'][_ci] * FPS))
    for d_ in range(0, 10): _add(_c0 + d_, zoom=1 + .13 * np.sin(np.pi * d_ / 9) ** 1.2)
_add(int(round(_T['b6']['t0'] * FPS)), flash=.7)                       # flash bridge into the money set
def fxapply(im, f):
    e = FXS.get(f)
    if not e: return im
    a = np.asarray(im.convert('RGB'))
    if e.get('blur'): a = cv2.blur(a, (int(e['blur']) | 1, 1))
    if e.get('zoom'):
        z = e['zoom']; M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), 0, z); a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if e.get('flash'): a = cv2.addWeighted(a, 1 - e['flash'], np.full_like(a, 255), e['flash'], 0)
    return Image.fromarray(a)
def srcframe(f):
    s = f / STR; i0 = min(int(s), n - 1); a = s - i0
    if STR == 1 or i0 >= n - 1 or a < .12 or a > .88 or (i0 + 1) in CUT or i0 in CUT: return opn(files[min(n - 1, int(round(s)))]).convert('RGB')
    return Image.blend(opn(files[i0]).convert('RGB'), opn(files[i0 + 1]).convert('RGB'), a)
for f in range(nout):
    t = f / FPS; im = fxapply(post(srcframe(f)).resize((W, H), Image.BICUBIC), f).convert('RGBA')
    for i, (c0, c1) in enumerate(times):
        if c0 <= t < c1:
            act = max([k for k, w_ in enumerate(ch[i]) if w_['s'] <= t + .02] or [0])
            if (i, act) not in cache:
                if len(cache) > 40: cache.clear()
                cache[(i, act)] = draw(i, act)
            im.alpha_composite(cache[(i, act)]); break
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('wrote', out, nout, 'frames')
