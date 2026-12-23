"""Ashen v4 = the complete CC0 'Cartoon Fox' (mint.gg). Shape untouched. Only the coat colour in its own texture changes; two extra copies of the texture hold half-closed and closed eyes."""
import numpy as np, cv2, json
d=np.load("/home/claude/fox_kit/dl/cartoon-old-man-character.npz"); v,f,uv,tex=d["v"],d["f"],d["uv"],d["tex"]; z0=v[:,2].min(); H=v[:,2].max()-z0; v=(v-[0,0,z0])/H; h,w=tex.shape[:2]; print("tex",w,h,"dims",np.ptp(v,axis=0).round(3), v.min(0).round(3), v.max(0).round(3))
# 3D position of every texel
P=np.full((h,w,3),np.nan,np.float32); N=np.zeros((h,w,3),np.float32); T=uv*[w,h]-.5; fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
for i in range(len(f)):
    a,b,c=T[i]; x0,y0=np.floor(np.min(T[i],0)-1).astype(int); x1,y1=np.ceil(np.max(T[i],0)+1).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,w-1),min(y1,h-1)
    if x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9: continue
    l0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den; l1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den; l2=1-l0-l1; m=(l0>-.35)&(l1>-.35)&(l2>-.35); m&=np.isnan(P[y0:y1+1,x0:x1+1,0])|((l0>=0)&(l1>=0)&(l2>=0)); q=l0[...,None]*v[f[i,0]]+l1[...,None]*v[f[i,1]]+l2[...,None]*v[f[i,2]]; P[y0:y1+1,x0:x1+1][m]=q[m]; N[y0:y1+1,x0:x1+1][m]=fn[i]
np.savez_compressed("gen4/man_maps.npz",P=P,N=N); im=tex.astype(np.float32)/255
# front view of the original, orthographic, to find the eyes
S=900; fr=np.zeros((S,S,3),np.uint8); zb=np.full((S,S),9e9); ok=~np.isnan(P[...,0]); ys,xs=np.where(ok); p=P[ok]; px=((p[:,0]+.5)*S).astype(int).clip(0,S-1); py=((1-p[:,2])*S).astype(int).clip(0,S-1); o=np.argsort(-p[:,1]); fr[py[o],px[o]]=tex[ys[o],xs[o]][:,::-1]; cv2.imwrite("gen4/man_front.png",cv2.medianBlur(fr,3))
