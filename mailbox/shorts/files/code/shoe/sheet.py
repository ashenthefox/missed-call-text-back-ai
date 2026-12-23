import sys, cv2, numpy as np, os
o=sys.argv[1]; L=[cv2.imread(f"st/{n}.jpg") for n in sys.argv[2:]]; L=[cv2.resize(x,(300,533),interpolation=cv2.INTER_AREA) for x in L]
for x,n in zip(L,sys.argv[2:]): cv2.putText(x,n,(5,16),0,.45,(0,255,255),1)
c=min(8,len(L))
while len(L)%c: L.append(np.zeros_like(L[0]))
cv2.imwrite(o,np.vstack([np.hstack(L[k:k+c]) for k in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,90])
