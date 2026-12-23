import cv2,numpy as np,json,os,re
UV=dict(head=(0,0,8,8,8),hat=(32,0,8,8,8),body=(16,16,8,12,4),jacket=(16,32,8,12,4),rarm=(40,16,4,12,4),rslv=(40,32,4,12,4),larm=(32,48,4,12,4),lslv=(48,48,4,12,4),rleg=(0,16,4,12,4),rpant=(0,32,4,12,4),lleg=(16,48,4,12,4),lpant=(0,48,4,12,4))
def slim(a): return a[20:32,54:56,3].max()==0 if a.shape[0]==64 else False
def load(f):
    a=cv2.imread(f,-1)
    if a is None or a.ndim!=3 or a.shape[2]!=4 or a.shape[:2]!=(64,64): return None
    return a
def flat(a,back=False,s=6,bg=None):
    """front (or back) view 16x32 with both layers"""
    o=np.zeros((34,18,4),np.float32); sl=slim(a); k='back' if back else 'front'
    def P(part,x,y,grow=0):
        u,v,w,h,d=UV[part]
        if sl and 'arm' in part or sl and 'slv' in part: w=3
        t=a[v+d:v+d+h,(u+d+w+d if back else u+d):(u+d+w+d if back else u+d)+w].astype(np.float32); al=t[...,3:]/255; r=o[y:y+h,x:x+w]; r[...,:3]=r[...,:3]*(1-al)+t[...,:3]*al; r[...,3:]=np.maximum(r[...,3:],t[...,3:])
    aw=3 if sl else 4; L=5-aw; 
    q=[('body',5,9),('jacket',5,9),('rleg' if not back else 'lleg',5,21),('rpant' if not back else 'lpant',5,21),('lleg' if not back else 'rleg',9,21),('lpant' if not back else 'rpant',9,21),('rarm' if not back else 'larm',L,9),('rslv' if not back else 'lslv',L,9),('larm' if not back else 'rarm',13,9),('lslv' if not back else 'rslv',13,9),('head',5,1),('hat',5,1)]
    for p,x,y in q: P(p,x,y)
    o=cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST); b=np.array(bg if bg is not None else (120,160,150),np.float32); return (o[...,:3]*(o[...,3:]/255)+b*(1-o[...,3:]/255)).astype(np.uint8)
