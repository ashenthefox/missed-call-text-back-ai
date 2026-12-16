#!/usr/bin/env python3
"""Deep per-short analysis for @shoebilly_67.  usage: python3 pipeline/analyze.py [--fresh]
Reads state/published.json, state/stats_log.json (run stats.py first, or --fresh does it), optional state/windsor_latest.json
(list of {video_title, views, average_view_duration, average_view_percentage, likes, shares, comments, subscribers_gained}).
Writes state/analysis_<date>.json and prints a digest. Pure measurement; thresholds from PLAYBOOK v9.1."""
import json,sys,os,re,statistics as S,datetime as D,subprocess
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); ST=os.path.join(R,'state')
if '--fresh' in sys.argv: subprocess.run([sys.executable,os.path.join(H,'stats.py')],check=True)
pub=json.load(open(f'{ST}/published.json')); log=json.load(open(f'{ST}/stats_log.json')); cur=log[-1]
wp=f'{ST}/windsor_latest.json'; wind={re.sub(r'\W+','',w['video_title'].lower())[:30]:w for w in (json.load(open(wp)) if os.path.exists(wp) else [])}
now=D.datetime.fromisoformat(cur['ts']).replace(tzinfo=D.timezone.utc) if D.datetime.fromisoformat(cur['ts']).tzinfo is None else D.datetime.fromisoformat(cur['ts'])
def norm(t): return re.sub(r'\W+','',re.sub(r'[^\x00-\x7f]','',t).lower())[:30]
def dt(s): return D.datetime.fromisoformat(s.replace('Z','+00:00'))
vids=cur['videos']; rows=[]
for vid,v in vids.items():
    age=(now-dt(v['pub'])).total_seconds()/3600
    # match to published.json by title, else by date+hour (12:30 ET = 17:30Z slot 1, 18:30 ET = 23:30Z slot 2 in winter)
    e=next((p for p in pub if norm(p.get('title',''))==norm(v['t'])),None)
    if not e:
        e=next((p for p in pub if p.get('zernio_post_id') and False),None)
    # velocity from previous snapshots
    prev=[s['videos'].get(vid) for s in log[:-1] if vid in s['videos']]
    vel=None
    if prev:
        ts0=[s['ts'] for s in log[:-1] if vid in s['videos']][-1]; dh=(now-D.datetime.fromisoformat(ts0).replace(tzinfo=D.timezone.utc)).total_seconds()/3600
        if dh>=0.5: vel=round((v['v']-prev[-1]['v'])/dh,1)
    slot_s=str((e or {}).get('slot') or '')
    slot=1 if '12:30' in slot_s or slot_s=='1' else 2 if '18:30' in slot_s or slot_s=='2' else None
    if not e: slot=1 if dt(v['pub']).hour==17 else 2 if dt(v['pub']).hour==23 else None
    w=wind.get(norm(v['t']),{})
    rows.append(dict(id=vid,title=v['t'],age_h=round(age,1),views=v['v'],likes=v['l'],comments=v['c'],dur_s=v['d'],like_rate=round(v['l']/max(v['v'],1),4),
      lane=(e or {}).get('lane'),slot=slot,family=(e or {}).get('family'),look=(e or {}).get('look_id'),test=((e or {}).get('test') or {}).get('variable'),
      ours=bool(e),vel_per_h=vel,avg_view_pct=w.get('average_view_percentage'),shares=w.get('shares'),subs=w.get('subscribers_gained')))
ours=[r for r in rows if r['ours']]; mature=[r for r in ours if r['age_h']>=72]
base=[r['views'] for r in mature]; med=S.median(base) if base else None
floor=S.median([x for x in base if med and x<5*med]) if base else None
def verdict(r):
    if r['age_h']<24: return 'TOO EARLY (<24 h)'
    if r['age_h']<26: return 'EARLY'
    v=r['views']
    if floor and v<0.25*floor: return 'DEAD (<25% of floor: likely never tested)'
    return 'PASS' if v>=6000 else 'NEAR' if v>=2400 else 'FAIL (floor band)' if v>=0.6*(floor or 1200) else 'FAIL (below floor)'
for r in rows: r['verdict']=verdict(r) if r['ours'] else 'not ours / unmatched'
def grp(key,minage=26):
    g={}
    for r in ours:
        if r['age_h']>=minage and r[key] is not None: g.setdefault(r[key],[]).append(r['views'])
    return {k:dict(n=len(v),median=S.median(v),max=max(v),flag='n<8: descriptive only' if len(v)<8 else 'check effect >=3x') for k,v in g.items()}
out=dict(ts=cur['ts'],channel=cur['channel'],floor_views=floor,median_views_mature=med,n_mature=len(mature),rows=sorted(rows,key=lambda r:r['age_h']),
  by_lane=grp('lane'),by_slot=grp('slot'),by_family=grp('family'),by_test=grp('test'),by_look=grp('look'))
d=cur['ts'][:10]; json.dump(out,open(f'{ST}/analysis_{d}.json','w'),indent=1)
print(f"channel {cur['channel']} | mature n={len(mature)} floor≈{floor} median≈{med}")
for r in out['rows'][-8:]: print(f"{r['age_h']:>6}h {r['views']:>6}v vel {r['vel_per_h']} lr {r['like_rate']:.3f} avp {r['avg_view_pct']} slot {r['slot']} {r['lane']} | {r['verdict']} | {r['title'][:40]}")
for k in ('by_lane','by_slot','by_family','by_test'): print(k,out[k])
