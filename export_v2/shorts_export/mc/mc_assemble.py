"""frames (720x1280) -> 1080x1920 + karaoke captions + audio -> mp4.  usage: mc_assemble.py <frames> <vo_dir> <audio.wav> <out.mp4> [max_frames]"""
import sys, os, subprocess, json, numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/scripts'); import captions60 as cp
fr, vo, aud, out = sys.argv[1:5]; MAXF = int(sys.argv[5]) if len(sys.argv) > 5 else None; FPS = 30; W, H = 1080, 1920
sw, lines = cp.word_times(vo); ch = cp.chunks(sw, W)
for i, c in enumerate(ch):
    c0 = c[0]['s']; c1 = c[-1]['e'] + .18
    if i + 1 < len(ch) and ch[i + 1][0]['s'] - c[-1]['e'] < 1.2: c1 = ch[i + 1][0]['s'] - .01
    for x in c: x['_w'] = (c0, c1)
files = sorted({f[:7]: f for f in sorted(os.listdir(fr)) if f.startswith('f_')}.values()); n = len(files) if MAXF is None else min(MAXF, len(files))
assert files and int(files[n - 1][2:7]) == n - 1, 'missing frames'
cache = {}; blank = Image.new('RGBA', (W, H), (0, 0, 0, 0))
p = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', aud,
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for i in range(n):
    t = i / FPS; im = Image.open(os.path.join(fr, files[i])).convert('RGB').resize((W, H), Image.BICUBIC).convert('RGBA'); st = None
    for c in ch:
        c0, c1 = c[0]['_w']
        if c0 <= t < c1:
            act = max([k for k, x in enumerate(c) if x['s'] <= t] or [0]); pop = min((t - c0) * 24, 3.0); sc = [.82, 1.08, 1.0, 1.0][int(pop)]; st = (id(c), act, sc); chunk = c; break
    if st is not None:
        if st not in cache: cache[st] = cp.draw_chunk(W, H, chunk, st[1], st[2])
        im.alpha_composite(cache[st])
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('wrote', out, n, 'frames')
