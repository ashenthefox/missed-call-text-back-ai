import sys; sys.path.insert(0,'src')
import numpy as np, collections
from region import load
b=(-768,-192,-257,319)
def L(d):
    r=load(d,*b,y0=-60,y1=200); return r[0],list(r[1])
A,pa=L('final_world/region'); B,pb=L('srv/myth/region'); print(A.shape)
ix={n:i for i,n in enumerate(pb)}; nx=len(pb); mp=np.array([ix.get(n,nx+i) for i,n in enumerate(pa)]); d=mp[A]!=B; print('blocks differing',int(d.sum()),'of',d.size)
c=d.any(0).reshape(32,16,32,16).any((1,3)); n=d.sum(0).reshape(32,16,32,16).sum((1,3)); print('chunks differing',int(c.sum()),'max in one',int(n.max()))
y,z,x=np.where(d); K=collections.Counter(zip((pa[i].split('[')[0] for i in A[d][:200000]),(pb[i].split('[')[0] for i in B[d][:200000]))); print(K.most_common(12))
Q=np.load('src/built.npz')['A']; T=np.load('src/terrain.npz')['A']; m=(Q!=T); print('inside built blocks',int((d[90:90+m.shape[0]]&m[:170]).sum()) )
for r in range(32): print(''.join('.' if not v else '+' if v<20 else '#' for v in n[r]))
