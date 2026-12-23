import numpy as np,json,cv2,sys
from scipy.cluster.hierarchy import linkage,fcluster
d=np.load('vis.npz');R=d['R'];G=d['G'];sh=np.load('shots.npy')
S=[('S1',0.3,116.4),('S2',118.3,252.8),('S3',257.8,377.2),('S4',377.3,486.4),('S5',487.0,600.0),('S6',607.3,648.0)]
def feat(a,b):
    i0=max(int(a/.2),0);i1=max(int(b/.2),i0+1);g=G[i0:i1].mean(0).reshape(9,3)
    n=g/ (g.mean()+1e-6); return np.r_[n.ravel()*60, g.mean()*0.15]
def story_shots(a,b): return [(int(i),s,e) for i,s,e in sh if s>=a-0.01 and e<=b+0.5]
T=float(sys.argv[1]) if len(sys.argv)>1 else 45
res={}
for n,a,b in S:
    ss=story_shots(a,b); X=np.array([feat(s,e) for _,s,e in ss]); Z=linkage(X,'average'); 
    out=[]
    for thr in (35,45,55,70):
        c=fcluster(Z,thr,'distance'); 
        # revisits: transitions into a cluster seen earlier
        seen=set();rev=0
        for k,x in enumerate(c):
            if k>0 and x!=c[k-1] and x in seen: rev+=1
            seen.add(x)
        out.append((thr,len(set(c)),rev))
    res[n]=out; print(n,'shots',len(ss),'(thr,clusters,returns)',out)
