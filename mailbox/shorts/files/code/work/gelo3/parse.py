import re, json, statistics as st
from datetime import datetime

D = '/home/claude/work/gelo3/'

def num(s):
    s = s.strip().lower().replace(',', '').replace(' views', '').replace(' subscribers', '')
    if s in ('no', 'no views', 'not visible', ''):
        return None
    m = re.match(r'^([\d.]+)\s*([kmb]?)$', s)
    if not m:
        return None
    v = float(m.group(1))
    return v * {'': 1, 'k': 1e3, 'm': 1e6, 'b': 1e9}[m.group(2)]

# ---------- copycat ----------
rows = []
lines = open(D + 'copycat.txt', encoding='utf8').read().splitlines()
mode = None
chans = []
for ln in lines:
    if ln.startswith('TABLE A'):
        mode = 'A'; continue
    if ln.startswith('TABLE B'):
        mode = 'B'; continue
    if ln.startswith('COLLECTION'):
        mode = None
    if mode == 'A' and re.match(r'^\d+ \| ', ln):
        left, ch, vw, age, dur = ln.rsplit(' | ', 4)
        n, title = left.split(' | ', 1)
        rows.append(dict(q=int(n), title=title, channel=ch, views=num(vw), views_raw=vw, age=age, dur=int(dur)))
    if mode == 'B' and ln.startswith('@'):
        p = ln.split(' | ')
        dates = [d.strip() for d in p[3].split(',')] if len(p) > 3 else []
        vids = int(re.sub(r'\D', '', p[2])) if len(p) > 2 else None
        chans.append(dict(handle=p[0], subs=num(p[1]), subs_raw=p[1], videos=vids, dates=dates))

# ---------- English audit ----------
en = open(D + 'en_audit.txt', encoding='utf8').read()
blocks = re.split(r'\n### ', en)
en_rows = []
for b in blocks[1:]:
    head = b.split('\n', 1)[0]
    g = lambda k: (re.search(r'- ' + k + r': (.*)', b) or [None, None])[1]
    r = dict(tag=head, title=g('Title'), id=g('Video ID'), views=num(g('Views') or ''),
             likes=num(g('Likes') or ''), comments=num(g('Comments') or ''), dur=float(re.sub(r'[^\d.]', '', g('Duration') or '0') or 0),
             date=g('Upload date') or g('Upload date shown'))
    r['likes_raw'] = g('Likes')
    en_rows.append(r)
en_pop = [r for r in en_rows if r['tag'].startswith('POPULAR')]
en_lat = [r for r in en_rows if r['tag'].startswith('LATEST')]

# ---------- Spanish record ----------
es = open(D + 'es_record.txt', encoding='utf8').read().splitlines()
es_rows = []
in_b = False
for ln in es:
    if ln.startswith('TABLE B'):
        in_b = True; continue
    if ln.startswith('TABLE C'):
        in_b = False
    if in_b and (ln.startswith('POPULAR |') or ln.startswith('LATEST |')):
        p = [x.strip() for x in ln.split(' | ')]
        es_rows.append(dict(list=p[0], rank=int(p[1]), id=p[2], title=p[4], en_title=p[5], views=int(p[7]),
                            likes=num(p[8]), comments=num(p[9]), ts=p[11], dur=int(p[12]), top_like=p[-5] if False else None,
                            raw=p))
# Table D (english counterparts)
tabD = []
inD = False
for ln in es:
    if ln.startswith('TABLE D'):
        inD = True; continue
    if ln.startswith('TABLE E'):
        inD = False
    if inD and re.match(r'^\d+ \| ', ln):
        p = [x.strip() for x in ln.split(' | ')]
        tabD.append(dict(rank=int(p[0]), es_id=p[1], es_title=p[2], en_id=p[3], en_title=p[4], en_ts=p[5], en_dur=p[6]))

json.dump(dict(copy=rows, chans=chans, en_pop=en_pop, en_lat=en_lat, es=[{k: v for k, v in r.items() if k != 'raw'} for r in es_rows], tabD=tabD),
          open(D + 'parsed.json', 'w'), indent=1, default=str)
print('copycat rows', len(rows), 'channels', len(chans))
print('en pop', len(en_pop), 'en lat', len(en_lat))
print('es rows', len(es_rows), 'popular', sum(r['list'] == 'POPULAR' for r in es_rows), 'latest', sum(r['list'] == 'LATEST' for r in es_rows))
print('tabD', len(tabD))
print('distinct channel names in table A:', len(set(r['channel'] for r in rows)))
print('distinct titles:', len(set(r['title'] for r in rows)))
print('queries per search no.:', {q: sum(1 for r in rows if r['q'] == q) for q in (1, 2, 3, 4)})
