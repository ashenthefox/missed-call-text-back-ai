from view import *
Q=np.load('built.npz'); S=Scene(Q['A'],Q['P']); a=[]
for i,(c,t,f) in enumerate([((-482,69.6,30),(-482,86,0),75),((-482,75,2),(-482,68,22),75),((-482,90,-12),(-482,97,-40),75)]): S.shot(f'x{i}.png',c,t,f,700,440,aa=1,spp=3); a.append(cv2.imread(f'x{i}.png'))
cv2.imwrite('x.png',np.hstack(a))
