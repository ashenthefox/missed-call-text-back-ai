import json, re, difflib, statistics as st
from datetime import datetime, timezone

D = '/home/claude/work/gelo3/'
P = json.load(open(D + 'parsed.json'))
cop, chans, enp, enl, es, tabD = P['copy'], P['chans'], P['en_pop'], P['en_lat'], P['es'], P['tabD']
med = st.median

def ts(s):
    return datetime.fromisoformat(s)

print('=== 1. CROSS-CHECK Spanish Table D vs English audit ===')
enid = {r['id']: r for r in enp + enl}
for t in tabD:
    e = enid.get(t['en_id'])
    if t['en_id'] == 'NOT FOUND':
        print(t['rank'], 'NOT FOUND'); continue
    if e is None:
        print(t['rank'], t['en_id'], 'not in English top-20/latest-20 -> views < 3,076,210 or not in latest'); continue
    print(t['rank'], t['en_id'], 'dur D=%s audit=%.1f' % (t['en_dur'], e['dur']), 'views', int(e['views']))

print()
print('=== 2. Spanish -> English lag and view ratio (popular top 10 matches) ===')
esid = {r['id']: r for r in es}
lags, ratios = [], []
for t in tabD:
    if t['en_id'] in ('NOT FOUND',): continue
    s = esid[t['es_id']]
    lag = (ts(t['en_ts']) - ts(s['ts'])).total_seconds() / 86400
    e = enid.get(t['en_id'])
    if e:
        r = e['views'] / s['views']
        ratios.append(r); lags.append(lag)
        print('%-12s lag %.1f d  es %.1fM  en %.1fM  ratio %.0f%%  en_dur %.0f es_dur %d' % (t['es_id'], lag, s['views']/1e6, e['views']/1e6, r*100, e['dur'], s['dur']))
    else:
        lags.append(lag)
        print('%-12s lag %.1f d  es %.1fM  en <3.08M' % (t['es_id'], lag, s['views']/1e6))
print('lag days: median %.1f min %.1f max %.1f (n=%d)' % (med(lags), min(lags), max(lags), len(lags)))
print('en/es view ratio: median %.0f%% min %.0f%% max %.0f%% (n=%d)' % (med(ratios)*100, min(ratios)*100, max(ratios)*100, len(ratios)))

print()
print('=== 3. Latest list: match English latest to Spanish latest by title ===')
es_lat = [r for r in es if r['list'] == 'LATEST']
def norm(s):
    return re.sub(r'[^a-z ]', '', s.lower().replace(' re ', ' are ')).strip()
pairs = []
for e in enl:
    best = max(es_lat, key=lambda s: difflib.SequenceMatcher(None, norm(e['title']), norm(s['en_title'])).ratio())
    sc = difflib.SequenceMatcher(None, norm(e['title']), norm(best['en_title'])).ratio()
    pairs.append((e, best, sc))
    print('%.2f | EN %-12s %-70s | ES %-12s %s' % (sc, e['id'], e['title'][:70], best['id'], best['en_title'][:60]))
json.dump([(e['id'], b['id'], sc) for e, b, sc in pairs], open(D + 'lat_pairs.json', 'w'))

print()
print('=== 4. English channel format and decay ===')
print('top-20 durations: min %.0f median %.0f max %.0f' % (min(r['dur'] for r in enp), med(r['dur'] for r in enp), max(r['dur'] for r in enp)))
print('latest-20 durations: min %.0f median %.0f max %.0f' % (min(r['dur'] for r in enl), med(r['dur'] for r in enl), max(r['dur'] for r in enl)))
def d(s):
    return datetime.strptime(s, '%d %b %Y')
dates = sorted(d(r['date']) for r in enp)
print('top-20 upload dates:', dates[0].date(), '->', dates[-1].date())
print('top-20 floor views:', int(min(r['views'] for r in enp)), ' ceiling:', int(max(r['views'] for r in enp)))
print('top-20 after 27 Oct:', [r['date'] for r in enp if d(r['date']) > datetime(2026, 10, 27)])
print('latest-20 views: median %d max %d min %d sum %d' % (med(r['views'] for r in enl), max(r['views'] for r in enl), min(r['views'] for r in enl), sum(r['views'] for r in enl)))
lr = [r['likes'] / r['views'] for r in enp if r['likes'] and r['views']]
print('top-20 likes/views: median %.2f%% min %.2f%% max %.2f%%' % (med(lr)*100, min(lr)*100, max(lr)*100))
cr = [(r['comments'] / r['views'], r['title'][:40], int(r['comments'])) for r in enp if r['comments'] is not None]
cr.sort(reverse=True)
print('comments/views top 3:', [(round(a*100, 3), t, c) for a, t, c in cr[:3]])
print('comments/views median %.4f%%' % (med(a for a, _, _ in cr)*100))
low = [r['title'][:35] for r in enp if r['comments'] is not None and r['comments'] < 40]
print('top-20 with <40 comments:', low)
# upload cadence on english: explicit dates only
from collections import Counter
cn = Counter(r['date'] for r in enl if re.match(r'\d', r['date']))
print('english latest per day (explicit dates):', dict(cn))

print()
print('=== 5. Spanish channel format ===')
pop = [r for r in es if r['list'] == 'POPULAR']
lat = es_lat
def tmpl(t):
    t = t.upper()
    if t.startswith('SOY ') or t.startswith('EN ESTA '):
        return 'I am an object/POV'
    if t.startswith('MITAD DEL MUNDO'):
        return 'Half the world'
    if t.startswith('SI '):
        return 'If X then Y'
    if t.startswith('NADIE') or t.startswith('AQUI NADIE') or t.startswith('AQUÍ NADIE'):
        return 'Nobody can X'
    if t.startswith('EN ESTE') or t.startswith('EN EL PUEBLO') or t.startswith('AQUI') or t.startswith('AQUÍ'):
        return 'In this town/world rule'
    return 'Other'
for name, lst in (('POPULAR', pop), ('LATEST', lat)):
    c = Counter(tmpl(r['title']) for r in lst)
    print(name, dict(c))
print('popular titles by template:')
for r in pop:
    print('  ', r['rank'], tmpl(r['title']), '|', r['title'][:55], '|', r['ts'][:10], '| %.1fM' % (r['views']/1e6))
print('latest by views:')
for r in sorted(lat, key=lambda r: -r['views'])[:6]:
    print('  ', tmpl(r['title']), '|', r['title'][:55], '|', r['ts'][:10], '| %.2fM' % (r['views']/1e6))
print('popular after 23 Oct:', [(r['ts'][:10], round(r['views']/1e6, 1), r['title'][:35]) for r in pop if r['ts'][:10] > '2026-10-23'])
print('popular durations: min %d median %d max %d' % (min(r['dur'] for r in pop), med(r['dur'] for r in pop), max(r['dur'] for r in pop)))
print('latest durations: min %d median %d max %d' % (min(r['dur'] for r in lat), med(r['dur'] for r in lat), max(r['dur'] for r in lat)))
print('latest views: median %d min %d max %d' % (med(r['views'] for r in lat), min(r['views'] for r in lat), max(r['views'] for r in lat)))
print('sum of top-20 es views %.0fM; sum latest-20 %.1fM' % (sum(r['views'] for r in pop)/1e6, sum(r['views'] for r in lat)/1e6))
# per-day es
ces = Counter(r['ts'][:10] for r in lat)
print('es latest per day:', dict(sorted(ces.items())))

print()
print('=== 6. Copycat map ===')
vals = [r for r in cop if r['views'] is not None]
def dist(rs):
    return sorted(set((r['title'][:50], r['channel'], int(r['views']), r['dur'], r['age']) for r in rs), key=lambda x: -x[2])
big1 = dist([r for r in vals if r['views'] >= 1e6])
big100 = dist([r for r in vals if r['views'] >= 1e5])
print('>=1M distinct shorts:', len(big1))
for x in big1: print('   ', x)
print('>=1M durations: min %d median %d max %d' % (min(x[3] for x in big1), med(x[3] for x in big1), max(x[3] for x in big1)))
print('>=100k distinct shorts:', len(big100), 'durations min %d median %d max %d' % (min(x[3] for x in big100), med(x[3] for x in big100), max(x[3] for x in big100)))
uniq = {r['title']: r for r in cop}.values()
allv = [r for r in uniq if r['views'] is not None]
print('all distinct shorts', len(allv), 'median views %d, median dur %d' % (med(r['views'] for r in allv), med(r['dur'] for r in allv)))
print('share of distinct results >=100k: %.0f%%' % (100 * len([r for r in allv if r['views'] >= 1e5]) / len(allv)))
print('share <5k views: %.0f%%' % (100 * len([r for r in allv if r['views'] < 5e3]) / len(allv)))
print()
print('Minecraft lane (search 1):')
for r in sorted([r for r in cop if r['q'] == 1], key=lambda r: -(r['views'] or 0)):
    print('   %-45s %-18s %8s %4ss %s' % (r['title'][:45], r['channel'][:18], r['views_raw'], r['dur'], r['age']))
print('minecraft results with views: median %d' % med(r['views'] for r in cop if r['q'] == 1 and r['views'] is not None))
print('minecraft dur median %d' % med(r['dur'] for r in cop if r['q'] == 1))

print()
print('Channels (table B): subs, videos, subs/video, uploads on 11 Dec, uploads on 12 Dec, listed span')
rowsB = []
for c in chans:
    n11 = c['dates'].count('11 Dec 2026'); n12 = c['dates'].count('12 Dec 2026')
    spv = c['subs'] / c['videos'] if c['subs'] and c['videos'] else None
    rowsB.append((c['handle'], c['subs'], c['videos'], spv, n11, n12, c['dates'][-1] if c['dates'] else None))
for r in sorted(rowsB, key=lambda r: -(r[1] or 0)):
    print('  %-20s subs %-8s vids %-4s subs/vid %-7s 11Dec=%s 12Dec=%s oldest-listed=%s' % (r[0], int(r[1]) if r[1] else None, r[2], round(r[3], 1) if r[3] else None, r[4], r[5], r[6]))
heavy = [r for r in rowsB if (r[4] + r[5]) >= 4]
print('channels with >=4 uploads on 11-12 Dec:', len(heavy), 'of', len(rowsB), '; their median subs/video', med(r[3] for r in heavy if r[3]))
grow = [r for r in rowsB if r[3] and r[3] >= 100]
print('channels with >=100 subs/video:', [(r[0], round(r[3])) for r in grow])
low = [r for r in rowsB if r[3] and r[3] < 10]
print('channels with <10 subs/video:', len(low), 'of', len([r for r in rowsB if r[3]]))
# newest-listed start dates: oldest listed date within 10 for channels with <10 videos
print('channels not inspected (display names without a handle in table B): %d names vs 25 handles' % len(set(r['channel'] for r in cop)))
