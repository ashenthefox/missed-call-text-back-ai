import numpy as np, json, collections
M=np.load('m1.npz')['M']; R=np.load('m2.npy'); dh=np.load('dh.npy'); cutm=np.load('cut.npy'); inl=R[:,3]
t=json.load(open('/home/claude/work/gelo/tr.json')); segst=np.array([s['s']-14.3 for s in t])
chunks=json.load(open('chunks.json')); chst=np.array([c[0] for c in chunks])
n=len(M); story=np.abs(M[:,3]-22.4)<0.8
S=[('S1 Nobody steps on the ground',0.3,116.4),('S2 Nobody says their name',118.3,252.8),('S3 Haunted son (In this world)',257.8,377.2),('S4 Nobody can poop',377.3,486.4),('S5 Nobody uses their hands',487.0,600.0),('S6 Red is forbidden',607.3,648.0),('S7 Fridge (partial)',652.0,655.9)]
# dedupe cuts (merge consecutive indices)
ci=[i for i in range(1,n) if cutm[i]]; keep=[]
for i in ci:
    if keep and i-keep[-1]<=1: 
        if inl[i]<inl[keep[-1]]: keep[-1]=i
    else: keep.append(i)
ct=np.array([(i-0.5)*0.2 for i in keep]); print('raw',len(ci),'merged',len(keep))
res={}
allshots=[]
for name,a,b in S:
    c=ct[(ct>a+0.3)&(ct<b-0.1)]; edges=np.r_[a,c,b]; L=np.diff(edges); 
    res[name]=dict(dur=round(b-a,1),cuts=int(len(c)),cuts_per_s=round(len(c)/(b-a),3),mean_shot=round(L.mean(),2),median_shot=round(float(np.median(L)),2),p10=round(float(np.percentile(L,10)),2),p90=round(float(np.percentile(L,90)),2),max_shot=round(float(L.max()),1))
    for k in range(len(L)): allshots.append((name,edges[k],edges[k+1]))
    print(name,res[name])
L=np.array([s[2]-s[1] for s in allshots]); print('ALL shots',len(L),'mean %.2f median %.2f'%(L.mean(),np.median(L)),'cuts/s over stories',round(len(L)/sum(b-a for _,a,b in S),3))
bins=[0,0.5,1,1.5,2,3,4,6,100]; h,_=np.histogram(L,bins); print('shot length hist',[(f'{bins[i]}-{bins[i+1]}',int(h[i]),round(h[i]/len(L)*100,1)) for i in range(len(h))])
# alignment: cuts vs segment starts / caption chunk starts, with circular-shift baseline
def near(cutsT,ref,tol): 
    return np.mean([np.min(np.abs(ref-x))<=tol for x in cutsT])
cts=ct[(ct>1)&(ct<650)]
rng=np.random.default_rng(1)
for nm,ref in (('segment(phrase) starts',segst),('caption chunk starts',chst)):
    obs=near(cts,ref,0.25); base=np.mean([near((cts+rng.uniform(5,600))%650,ref,0.25) for _ in range(30)])
    print(f'cuts within 0.25 s of {nm}: {obs*100:.0f}% (random baseline {base*100:.0f}%)')
off=[ (x-segst[np.argmin(np.abs(segst-x))]) for x in cts]; off=np.array(off); print('cut minus nearest phrase start (s): median %.2f'%np.median(off), 'within +-0.1:',round(np.mean(np.abs(off)<=0.1)*100),'%')
# fraction of phrase starts that have a cut within 0.3 s
print('phrase starts with a cut within 0.3 s:',round(np.mean([np.min(np.abs(cts-s))<=0.3 for s in segst[(segst>1)&(segst<650)]])*100),'%')
# camera per shot
rows=[]
for name,s0,s1 in allshots:
    i0=int(round(s0/0.2))+1; i1=int(round(s1/0.2))  # steps i0..i1-1 are inside shot (step i = frame i-1 -> i)
    st=[i for i in range(i0,i1) if story[i] and not cutm[i] and inl[i]>=12 and not np.isnan(R[i,4])]
    d=(s1-s0)
    if len(st)<2: rows.append((name,s0,s1,d,np.nan,np.nan,np.nan,np.nan,np.nan,np.nan)); continue
    z=R[st,6]*5; px=R[st,4]*5; py=R[st,5]*5; ro=R[st,7]*5
    rows.append((name,s0,s1,d,z.mean(),px.mean(),py.mean(),np.hypot(px,py).mean(),np.abs(ro).mean(),len(st)))
A=np.array([[r[3],r[4],r[5],r[6],r[7],r[8],r[9]] for r in rows],float); ok=~np.isnan(A[:,1]); print('shots with camera estimate',int(ok.sum()),'/',len(A))
z=A[ok,1]; px=A[ok,2]; py=A[ok,3]; sp=A[ok,4]; ro=A[ok,5]
cat=[]
for zz,x,y in zip(z,px,py):
    if abs(zz)<1.0 and np.hypot(x,y)<1.5: cat.append('static / locked')
    elif abs(zz)>=max(1.0,np.hypot(x,y)*0.6): cat.append('push-in (zoom in)' if zz>0 else 'pull-out (zoom out)')
    else: cat.append('pan/tilt/track')
cc=collections.Counter(cat); print({k:(v,round(v/len(cat)*100,1)) for k,v in cc.items()})
print('zoom pct/s abs: median %.2f p90 %.2f ; push-in median rate %.2f ; pull-out median %.2f'%(np.median(np.abs(z)),np.percentile(np.abs(z),90),np.median(z[z>1]) if (z>1).any() else 0,np.median(z[z<-1]) if (z<-1).any() else 0))
print('pan/tilt speed pct/s of content width/height: median %.2f p90 %.2f ; |rot| deg/s median %.2f p90 %.2f'%(np.median(sp),np.percentile(sp,90),np.median(ro),np.percentile(ro,90)))
# horizontal vs vertical dominance among pan shots
pm=[(x,y) for (zz,x,y),c in zip(zip(z,px,py),cat) if c.startswith('pan')]; 
print('pan shots: L/R share',round(np.mean([abs(x)>abs(y) for x,y in pm])*100),'% horizontal;', 'rightward',round(np.mean([x>0 for x,y in pm if abs(x)>abs(y)])*100),'pct of horizontal pans move image right (camera pans left)')
# total zoom per shot
tot=z*A[ok,0]/100; print('total zoom across shot pct: median %.1f p90 %.1f'%(np.median(np.abs(tot)),np.percentile(np.abs(tot),90)))
json.dump(dict(stories=res,cuts_t=[float(x) for x in ct]),open('pace.json','w'))
np.save('shots.npy',np.array([(i,s[1],s[2]) for i,s in enumerate(allshots)])); json.dump([(r[0],float(r[1]),float(r[2]),float(r[3]),*(None if np.isnan(v) else float(v) for v in r[4:9])) for r in rows],open('shots_cam.json','w'))
