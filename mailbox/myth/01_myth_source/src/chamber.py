import sys; sys.path.insert(0,'src'); from region import *
import cv2
x0,z0,x1,z1=-660,-190,-460,10
A,P=load('srv/myth/region',x0,z0,x1,z1,-64,130)
nm=np.array([p.split('[')[0] for p in P]); tuff=np.isin(nm,[n for n in nm if 'tuff' in n and n!='tuff' or 'copper' in n and 'ore' not in n and 'raw' not in n]); air=np.isin(nm,['air','cave_air'])
t=tuff[A]; ys,zs,xs=np.where(t); print('chamber box',xs.min()+x0,xs.max()+x0,ys.min()-64,ys.max()-64,zs.min()+z0,zs.max()+z0,len(ys))
img=np.zeros((201,201,3),np.uint8); img[...,1]=(t.sum(0)*6).clip(0,255)
import collections
c=collections.Counter(p for p in np.array(P)[A[t|np.isin(nm,['vault','trial_spawner'])[A]]].tolist() if 'vault' in p or 'spawner' in p); print(c)
for y,z,x in zip(*np.where(np.isin(nm,['vault'])[A])): print('vault',x+x0,y-64,z+z0,P[A[y,z,x]])
for y,z,x in zip(*np.where(np.isin(nm,['trial_spawner'])[A])): img[z,x]=(0,0,255)
cv2.imwrite('src/ch.png',cv2.resize(img,None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST))
np.savez('src/ch.npz',A=A,P=np.array(P))
