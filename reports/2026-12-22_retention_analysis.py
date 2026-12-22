import json,glob,numpy as np
from collections import defaultdict
L=lambda k:json.load(open(glob.glob('*'+k+'.txt')[0]))['data']
m={r['video']:r for r in L('e766daf0')}
ret=defaultdict(dict); rel=defaultdict(dict)
for k in('36d566c3','f45c806d'):
    for r in L(k): ret[r['video']][round(r['elapsed_video_time_ratio'],2)]=r['audience_watch_ratio']; rel[r['video']][round(r['elapsed_video_time_ratio'],2)]=r['relative_retention_performance']
def sec(v): h,a,b=m[v]['video_length'].split(':'); return int(a)*60+int(b)
def at(d,v,t): 
    x=min(1,max(.01,round(t/sec(v),2))); return d[v].get(x)
rows=[]
for v in ret:
    if v not in m or not ret[v]: continue
    r=m[v]; rows.append((r['views'],v))
rows.sort(reverse=True)
print('views eng% apv dur | watch ratio at 1s 2s 3s 5s 8s 12s 50% 75% 95% | rel at 1s 3s 5s 50% 95% | like/1k share/1k sub/1k | title')
A=[]
for vw,v in rows:
    r=m[v]; e=100*(r['engaged_views'] or 0)/vw
    w=[at(ret,v,t) for t in(1,2,3,5,8,12)]+[ret[v].get(x) for x in(.5,.75,.95)]
    q=[at(rel,v,t) for t in(1,3,5)]+[rel[v].get(x) for x in(.5,.95)]
    f=lambda z:' '.join('%.2f'%i if i is not None else ' -- ' for i in z)
    k=lambda n:1000*(r[n] or 0)/vw
    print(f"{int(vw):6d} {e:4.0f} {r['average_view_percentage']:5.0f} {sec(v):3d} | {f(w)} | {f(q)} | {k('likes'):.1f} {k('shares'):.1f} {k('subscribers_gained'):.1f} | {r['video_title'][:44]}")
    A.append((vw,e,r['average_view_percentage'],sec(v),w,q,k('likes'),k('shares'),k('subscribers_gained'),v))
from math import log
def sp(x,y):
    x=np.argsort(np.argsort(x));y=np.argsort(np.argsort(y)); return np.corrcoef(x,y)[0,1]
B=[a for a in A if a[0]>500]
vv=[a[0] for a in B]
for n,g in (('engaged%',lambda a:a[1]),('apv',lambda a:a[2]),('dur',lambda a:a[3]),('w1s',lambda a:a[4][0]),('w3s',lambda a:a[4][2]),('w5s',lambda a:a[4][3]),('w50%',lambda a:a[4][6]),('w95%',lambda a:a[4][8]),('rel1s',lambda a:a[5][0]),('rel5s',lambda a:a[5][2]),('rel50',lambda a:a[5][3]),('rel95',lambda a:a[5][4]),('likes/1k',lambda a:a[6]),('shares/1k',lambda a:a[7])): print('spearman views vs',n,round(sp(vv,[g(a) for a in B]),2),'n',len(B))
# day curve
D=defaultdict(list)
for r in L('4d4cdd67'): D[r['video']].append((r['date'],int(r['views']),int(r['engaged_views'])))
print()
for vw,v in rows:
    s=sorted(D[v]); print(v,m[v]['video_title'][:28],' '.join(f"{b}" for a,b,c in s[:7]),'| day1 eng%',round(100*s[0][2]/max(1,s[0][1])) if s else None)
C=L('64c0f214')
for a in('ShoeBilly_','AshenTheFox'):
    c=sorted([r for r in C if r['account_name']==a],key=lambda r:-r['views']); t=sum(r['views'] for r in c); print(a,int(t),[(r['country'],round(100*r['views']/t),round(r['average_view_percentage'])) for r in c[:12]])
print('\n== length split (public, >500 views)')
from statistics import median as M
for n,g in(('<=25s',lambda s:s<=25),('26-28s',lambda s:26<=s<=28),('>=29s',lambda s:s>=29)):
    x=[a for a in B if g(a[3])]
    if x: print(n,len(x),'views',M(a[0] for a in x),'apv',round(M(a[2] for a in x)),'rel1',round(M(a[5][0] for a in x),2),'rel5',round(M(a[5][2] for a in x),2),'rel50',round(M(a[5][3] for a in x),2),'engaged',round(M(a[1] for a in x)))
print('median rel1',M(a[5][0] for a in B),'rel5',M(a[5][2] for a in B))
print('== steepest 2-second loss after 1.5s, per video')
for vw,v in rows:
    d=sec(v); pts=[(round(x*d,1),ret[v][x]) for x in sorted(ret[v])]
    best=(0,0)
    for i,(t,w) in enumerate(pts):
        if t<1.5: continue
        for t2,w2 in pts[i:]:
            if t2-t>=2: 
                if w-w2>best[0]: best=(round(w-w2,2),t)
                break
    end=ret[v].get(1.0); print(int(vw),m[v]['video_title'][:34],'| biggest 2s drop',best,'| start->2s',round(pts[0][1]-min(pts,key=lambda p:abs(p[0]-2))[1],2),'| last',end)
c=json.load(open('state.json')) if False else None
print('\n== CURVES')
import math
def cur(v): return [round(ret[v][min(1,max(.01,round(max(t,.25)/sec(v),2)))],2) for t in range(0,21)]
obj=[a[9] for a in B if 'smp' not in m[a[9]]['video_title'].lower() and '#shorts' not in m[a[9]]['video_title'] and a[9]!='jBEwyvSkuEc']
print('manhole',cur('jBEwyvSkuEc'))
C=[cur(v) for v in obj if sec(v)>=22]; print('others n',len(C),[round(M([c[t] for c in C]),2) for t in range(21)])
early=[(r,) for r in rows]
cl=0
for vw,v in rows:
    d=sec(v); w=lambda t: ret[v][min(1,max(.01,round(t/d,2)))]
    a,b=w(4),w(6); cl+= (a-b)
    print(m[v]['video_title'][:30],'loss 2-4s',round(w(2)-w(4),2),'loss 4-6s',round(a-b,2),'loss 6-8s',round(b-w(8),2))
