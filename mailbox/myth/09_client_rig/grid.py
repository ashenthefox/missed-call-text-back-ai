import cv2,numpy as np,sys
fs=sys.argv[2:]; r=[cv2.resize(cv2.imread(f),(640,360),interpolation=cv2.INTER_AREA) for f in fs]
while len(r)%2: r.append(np.zeros_like(r[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]))
