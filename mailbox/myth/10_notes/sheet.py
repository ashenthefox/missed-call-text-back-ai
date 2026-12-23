import sys,json; sys.path.insert(0,'/home/claude/skins'); from rend import *
K=json.load(open('/home/claude/skins/keep.json')); IX={v['h']:i for i,v in enumerate(K)}
def sheet(ids,out,cols=16,s=4):
    T=[]
    for i in ids:
        a=load(f"/home/claude/skins/raw/{K[i]['h']}.png"); f=np.hstack([flat(a,s=s),flat(a,True,s=s)]); f=cv2.copyMakeBorder(f,15,2,1,1,cv2.BORDER_CONSTANT,value=(30,30,30)); cv2.putText(f,str(i),(3,12),0,.42,(0,255,255),1,cv2.LINE_AA); T.append(f)
    while len(T)%cols: T.append(np.full_like(T[0],30))
    cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,88])
