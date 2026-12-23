import pickle,numpy as np,json
R=pickle.load(open('cam4_rows.pkl','rb'))
g=lambda k:np.array([r.get(k,np.nan) for r in R])
t,d,hc,inl,s,tx,ty,res,rot=g('t'),g('d'),g('hc'),g('inl'),g('s'),g('tx'),g('ty'),g('res'),g('rot')
cuts=np.load('cuts_native.npy')
ST=[('S1 ground',0.3,116.4),('S2 names',118.3,252.8),('S3 haunted son',257.8,377.2),('S4 poop',377.3,486.4),('S5 hands',487.0,600.0),('S6 red',607.3,648.0)]
CW,CH=199.0,345.0
shots=[]
bounds=np.concatenate([[0],cuts,[t[-1]]])
for a,b in zip(bounds[:-1],bounds[1:]):
    m=(t>=a+0.07)&(t<b-0.01)
    if m.sum()<4: continue
    ix=np.where(m)[0]
    ls=np.log(np.where(np.isfinite(s[ix]),s[ix],1.0))
    z=np.cumsum(ls); zt=z[-1]
    px=np.cumsum(np.nan_to_num(tx[ix]))/CW; py=np.cumsum(np.nan_to_num(ty[ix]))/CH
    # shake: high-pass of per-step translation
    k=7; ker=np.ones(k)/k
    if len(ix)>=9:
        hx=np.nan_to_num(tx[ix])-np.convolve(np.nan_to_num(tx[ix]),ker,'same'); hy=np.nan_to_num(ty[ix])-np.convolve(np.nan_to_num(ty[ix]),ker,'same')
        sh=float(np.sqrt((hx[3:-3]**2+hy[3:-3]**2).mean()))/CW*100
    else: sh=0.0
    dur=b-a
    ease=None
    if abs(zt)>0.04 and len(z)>=10:
        zc=z/z[-1]; n=len(zc); ease=(float(zc[n//4]),float(zc[n//2]),float(zc[3*n//4]))
    shots.append(dict(a=float(a),b=float(b),dur=float(dur),zoom=float(np.expm1(zt)*100),panx=float(px[-1]*100),pany=float(py[-1]*100),shake=sh,
        energy=float(np.nanmedian(res[ix])),dmean=float(np.nanmean(d[ix])),rot=float(np.degrees(np.nansum(rot[ix]))),ease=ease,inl=float(np.nanmedian(inl[ix]))))
def klass(x):
    pan=np.hypot(x['panx'],x['pany'])
    z=x['zoom']
    if abs(z)<2.5 and pan<4: return 'static'
    if abs(z)>=pan*0.6 and z>=2.5: return 'push-in'
    if abs(z)>=pan*0.6 and z<=-2.5: return 'pull-out'
    return 'pan/tilt'
for x in shots: x['cls']=klass(x)
json.dump(shots,open('shots4.json','w'))
print('shots',len(shots))
def story_of(x):
    mid=(x['a']+x['b'])/2
    for n,a,b in ST:
        if a<=mid<b: return n
    return None
from collections import Counter,defaultdict
by=defaultdict(list)
for x in shots:
    n=story_of(x)
    if n: by[n].append(x)
print('\nstory | shots | cuts/s | median shot s | push-in % | pull-out % | pan/tilt % | static % | median zoom of push (%) | median shake % width | median energy')
for n,a,b in ST:
    L=by[n]; c=Counter(x['cls'] for x in L); N=len(L)
    push=[x['zoom'] for x in L if x['cls']=='push-in']
    print('%-15s %3d %.2f %.2f | %2.0f %2.0f %2.0f %2.0f | %.1f | %.2f | %.2f'%(n,N,N/(b-a),np.median([x['dur'] for x in L]),100*c['push-in']/N,100*c['pull-out']/N,100*c['pan/tilt']/N,100*c['static']/N,np.median(push) if push else 0,np.median([x['shake'] for x in L]),np.median([x['energy'] for x in L])))
allL=[x for L in by.values() for x in L]
c=Counter(x['cls'] for x in allL); N=len(allL)
print('ALL',N,{k:round(100*v/N,1) for k,v in c.items()})
print('push zoom pct: median %.1f p25 %.1f p75 %.1f p90 %.1f'%tuple(np.percentile([x['zoom'] for x in allL if x['cls']=='push-in'],[50,25,75,90])))
print('push zoom per second: median %.1f'%np.median([x['zoom']/x['dur'] for x in allL if x['cls']=='push-in']))
eases=np.array([x['ease'] for x in allL if x['ease'] is not None and x['cls']=='push-in'])
print('push ease profile (share of zoom done by 25/50/75%% of shot): %s (linear would be .25 .5 .75) n=%d'%(np.round(np.median(eases,axis=0),2),len(eases)))
print('shake pct of width per step: p50 %.2f p90 %.2f p99 %.2f'%tuple(np.percentile([x['shake'] for x in allL],[50,90,99])))
sk=[x for x in allL if x['shake']>1.2]
print('shots with strong shake (>1.2%% width rms/step): %d (%.1f%%)'%(len(sk),100*len(sk)/N))
print('push-in start-of-shot vs: dur short(<1s) share %.0f%%'%(100*np.mean([x['dur']<1 for x in allL])))
# zoom ranges by shot length
for lo,hi in ((0,0.8),(0.8,1.4),(1.4,2.2),(2.2,9)):
    L=[x for x in allL if lo<=x['dur']<hi]; c=Counter(x['cls'] for x in L)
    print('shot %.1f-%.1f s: n=%d  push %.0f%% pull %.0f%% pan %.0f%% static %.0f%%  median zoom %.1f%%'%(lo,hi,len(L),100*c['push-in']/len(L),100*c['pull-out']/len(L),100*c['pan/tilt']/len(L),100*c['static']/len(L),np.median([x['zoom'] for x in L])))
