"""qa_poop2.py <video.mp4> <out_prefix>: one frame per camera cut (middle of each cut) -> contact sheets of 12, plus loudness and duration."""
import sys, json, subprocess, os
from PIL import Image, ImageDraw
vid, pre = sys.argv[1], sys.argv[2]
sh = json.load(open('/home/claude/work/mc/shots_blink.json'))
items = []
for i, s in enumerate(sh):
    cu = s['cuts'] + [s['t1']]
    for j in range(len(s['cuts'])): items.append((f"{i + 1}.{j}", (cu[j] + cu[j + 1]) / 2))
tmp = '/tmp/qa_fr'; os.makedirs(tmp, exist_ok=True)
for name, t in items:
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{t:.3f}', '-i', vid, '-frames:v', '1', '-vf', 'scale=270:480', f'{tmp}/{name}.png'], check=True)
tw, th = 270, 480
for s0 in range(0, len(items), 12):
    ch = items[s0:s0 + 12]; im = Image.new('RGB', (tw * 6, th * 2), (20, 20, 20))
    for k, (name, t) in enumerate(ch):
        a = Image.open(f'{tmp}/{name}.png'); d = ImageDraw.Draw(a); d.text((4, 4), f'{name} {t:.1f}s', fill=(255, 255, 0)); im.paste(a, ((k % 6) * tw, (k // 6) * th))
    im.save(f'{pre}_{s0 // 12}.jpg', quality=82)
print(len(items), 'cuts ->', pre)
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', vid, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode()
print(r[r.rfind('Integrated loudness'):][:200].replace('\n', ' '))
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,r_frame_rate', '-of', 'csv=p=0', vid], capture_output=True).stdout.decode())
