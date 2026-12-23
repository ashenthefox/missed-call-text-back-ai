import time; from view import *
Q=np.load('built.npz'); S=Scene(Q['A'],Q['P']); t=time.time()
S.shot('v1.png',(-430,150,175),(-484,78,20),62,960,600,aa=1,spp=3); print(time.time()-t)
S.shot('v2.png',(-482,72,92),(-482,84,20),75,960,600,aa=1,spp=3)
S.shot('v3.png',(-560,150,200),(-600,85,60),70,960,600,aa=1,spp=3)
S.shot('v4.png',(-428,104,150),(-428,66,95),65,960,600,aa=1,spp=3)
a=[cv2.imread(f'v{i}.png') for i in(1,2,3,4)]; cv2.imwrite('v.png',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]))
