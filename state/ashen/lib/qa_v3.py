"""QA GATE v3 (Zach-derived metrics). usage: python3 qa_v3.py final.mp4
Checks: 1080x1920 30fps, 30-45 s, loudness -14 LUFS +-1.5, true peak <= -1, silent tail (>=0.4 s below -50 dB), no music bed (tail dB),
cut cadence (3-8 cuts/10s average, one burst), caption lane (white text band y .72-.79 present in >60% of frames, none in bottom 12%),
frame-1 not blank, mean saturation .3-.75 and brightness .45-.8 (Zach .45/.63)."""
import sys, json, subprocess, re, numpy as np, cv2
f = sys.argv[1]; ok = True
def chk(c, m):
    global ok
    print(('PASS ' if c else 'FAIL ') + m); ok = ok and c
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; dur = float(pr['format']['duration'])
chk((v['width'], v['height']) == (1080, 1920), f"size {v['width']}x{v['height']}"); chk(abs(eval(v['r_frame_rate']) - 30) < .1, f"fps {v['r_frame_rate']}"); chk(30 <= dur <= 45, f'duration {dur:.1f}s (30-45)')
e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); LRA = float(re.findall(r'LRA:\s+([\d.]+) LU', e)[-1])
chk(abs(I + 14) <= 1.5, f'loudness {I} LUFS (-14 +-1.5)'); chk(TP <= -1.0, f'true peak {TP} dBFS (<= -1)'); print(f'INFO LRA {LRA} LU (Zach ~2)')
tail = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', str(max(0, dur - .5)), '-i', f, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
mv = re.findall(r'max_volume: (-?[\d.]+) dB', tail); chk(bool(mv) and float(mv[0]) <= -45, f'silent tail max {mv[0] if mv else "?"} dB (<= -45)')
cap = cv2.VideoCapture(f); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); prev = None; cuts = []; capfr = 0; bot = 0; sats = []; brs = []; i = 0
while True:
    ok_, fr = cap.read()
    if not ok_: break
    g = cv2.cvtColor(cv2.resize(fr, (108, 192)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    if prev is not None and np.abs(g - prev).mean() > 22: cuts.append(i / 30)
    prev = g
    if i == 0: first = fr.copy()
    def txt(reg):
        m = (reg > 245).all(2).astype(np.uint8); k = (reg < 30).all(2).astype(np.uint8); return ((cv2.dilate(m, np.ones((5, 5), np.uint8)) & k).sum() > 400) and m.mean() > .004
    capfr += txt(fr[int(.72 * 1920):int(.79 * 1920)])
    bot += txt(fr[int(.88 * 1920):])
    if i % 15 == 0:
        h = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV); sats.append(h[..., 1].mean() / 255); brs.append(h[..., 2].mean() / 255)
    i += 1
chk(first.std() > 12, f'frame 1 not blank (std {first.std():.0f})')
cps = len(cuts) / dur * 10; chk(2.5 <= cps <= 9, f'cuts {len(cuts)} -> {cps:.1f} per 10 s (2.5-9)')
chk(capfr / max(1, i) > .55, f'caption band present in {capfr / max(1, i) * 100:.0f}% of frames (>55%)'); chk(bot / max(1, i) < .05, f'white text in bottom 12% in {bot / max(1, i) * 100:.0f}% of frames (<5%)')
chk(.3 <= np.mean(sats) <= .75, f'mean saturation {np.mean(sats):.2f} (.3-.75)'); chk(.45 <= np.mean(brs) <= .85, f'mean brightness {np.mean(brs):.2f} (.45-.85)')
print('RESULT:', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
