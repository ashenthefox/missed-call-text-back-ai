# write structure templates for everything that differs from the natural terrain (plus padding, so a reset repairs craters)
import numpy as np, struct, gzip, os, shutil, json
from scipy.ndimage import binary_dilation
Q=np.load('built.npz'); T=np.load('terrain.npz'); A=Q['A']; P=[str(p) for p in Q['P']]
X0,Z0,Y0=-768,-192,30
ch=A!=T['A']; cols=ch.any(0); cols=binary_dilation(cols,iterations=3)
m=np.zeros_like(ch); yy=np.arange(A.shape[0])[:,None,None]
lo=np.where(ch.any(0),ch.argmax(0),999); hi=np.where(ch.any(0),A.shape[0]-1-ch[::-1].argmax(0),-1)
from scipy.ndimage import minimum_filter,maximum_filter
lo=minimum_filter(lo,7); hi=maximum_filter(hi,7)
m=(yy>=lo-3)&(yy<=hi+2)&cols[None]
D='/home/claude/myth/pack/data/myth/structure'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
def s(t): b=t.encode(); return struct.pack('>H',len(b))+b
def tag(t,n): return bytes([t])+s(n)
out=[]
for y in range(0,A.shape[0],48):
  for z in range(0,512,48):
    for x in range(0,512,48):
      mm=m[y:y+48,z:z+48,x:x+48]
      if not mm.any() or not ch[y:y+48,z:z+48,x:x+48].any(): continue
      sub=A[y:y+48,z:z+48,x:x+48]; ys,zs,xs=np.where(mm); v=sub[mm]; u,inv=np.unique(v,return_inverse=True)
      b=bytearray(b'\x0a\x00\x00'+tag(3,'DataVersion')+struct.pack('>i',4671)+tag(9,'size')+b'\x03'+struct.pack('>iiii',3,*(sub.shape[2],sub.shape[0],sub.shape[1])))
      b+=tag(9,'palette')+b'\x0a'+struct.pack('>i',len(u))
      for i in u:
        n,_,p=P[i].partition('['); b+=tag(8,'Name')+s('minecraft:'+n)
        if p:
          b+=tag(10,'Properties')
          for kv in p[:-1].split(','): k,w=kv.split('='); b+=tag(8,k)+s(w)
          b+=b'\0'
        b+=b'\0'
      b+=tag(9,'blocks')+b'\x0a'+struct.pack('>i',len(v))
      th=tag(9,'pos')+b'\x03'+struct.pack('>i',3); st=tag(3,'state')
      for X,Y,Z,i in zip(xs.tolist(),ys.tolist(),zs.tolist(),inv.tolist()): b+=th+struct.pack('>iii',X,Y,Z)+st+struct.pack('>i',i)+b'\0'
      b+=tag(9,'entities')+b'\x0a'+struct.pack('>i',0)+b'\0'
      n=f'p{x//48}_{y//48}_{z//48}'; gzip.open(f'{D}/{n}.nbt','wb',6).write(b); out.append((n,x+X0,y+Y0,z+Z0))
json.dump(out,open('pieces.json','w')); print(len(out),'pieces',int(m.sum()),'blocks'); os.system(f'du -sh {D}')
