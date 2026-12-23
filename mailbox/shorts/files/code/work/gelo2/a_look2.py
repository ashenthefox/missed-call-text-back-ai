import numpy as np, cv2, json
ST={'S1':(0.3,116.4),'S2':(118.3,252.8),'S3':(257.8,377.2),'S4':(377.3,486.4),'S5':(487.0,600.0),'S6':(607.3,648.0)}
R=[]; 
for k,(a,b) in ST.items():
    for t in np.arange(a+1,b-1,2.0):
        f=int(t/0.2)+1; im=cv2.imread(f'frames/f_{f:05d}.jpg')[:984,:]
        # crop away status bar top 60 rows and right action rail (last 70 cols) 
        im=im[70:, :430]; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); h,w=g.shape
        lap=cv2.Laplacian(cv2.GaussianBlur(g,(3,3),0),cv2.CV_32F)**2
        cells=[lap[i*h//3:(i+1)*h//3, j*w//3:(j+1)*w//3].mean() for i in range(3) for j in range(3)]
        cen=cells[4]; bor=np.mean([c for i,c in enumerate(cells) if i!=4]); top=np.mean(cells[:3]); bot=np.mean(cells[6:])
        hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32); L=g
        yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2)/(w/2),(yy-h/2)/(h/2)); 
        edge=L[r>0.85].mean(); mid=L[r<0.4].mean()
        # flat-area noise: sky = top 15% rows where blue dominates
        sky=im[:int(h*.15)]; noise=float(np.std(sky.astype(np.float32)-cv2.GaussianBlur(sky,(0,0),2).astype(np.float32)))
        R.append(dict(s=k,t=t,cen=cen,bor=bor,top=top,bot=bot,edge=edge,mid=mid,p1=np.percentile(L,1),p50=np.percentile(L,50),p99=np.percentile(L,99),
                      sat=hsv[...,1].mean(),clip=(L>245).mean(),dark=(L<15).mean(),noise=noise,
                      b=im[...,0].mean(),g=im[...,1].mean(),r=im[...,2].mean()))
import statistics as st
def med(k,filt=None): v=[x[k] for x in R if filt is None or filt(x)]; return float(np.median(v))
print('frames',len(R))
print('sharpness centre/border median ratio %.2f ; top/bottom ratio %.2f' % (np.median([x['cen']/max(x['bor'],1e-6) for x in R]), np.median([x['top']/max(x['bot'],1e-6) for x in R])))
print('frames where centre >1.5x border: %.0f%%; border >1.5x centre: %.0f%%' % (100*np.mean([x['cen']>1.5*x['bor'] for x in R]),100*np.mean([x['bor']>1.5*x['cen'] for x in R])))
print('vignette edge/mid luminance median %.2f ; frames with edge<0.85*mid: %.0f%%' % (np.median([x['edge']/x['mid'] for x in R]), 100*np.mean([x['edge']<.85*x['mid'] for x in R])))
print('luma p1 %.0f p50 %.0f p99 %.0f ; clipped(>245) %.2f%% ; crushed(<15) %.2f%%' % (med('p1'),med('p50'),med('p99'),100*med('clip'),100*med('dark')))
print('saturation mean %.0f/255; flat-area noise std %.2f' % (med('sat'),med('noise')))
print('mean RGB median', round(med('r')),round(med('g')),round(med('b')), ' R/B %.2f' % np.median([x['r']/x['b'] for x in R]))
day=lambda x:x['p50']>95
print('day frames %.0f%% night/dusk %.0f%%' % (100*np.mean([day(x) for x in R]),100*np.mean([not day(x) for x in R])))
for k in ST: print(k,'median luma %.0f sat %.0f centre/border sharp %.2f'%(med('p50',lambda x:x['s']==k),med('sat',lambda x:x['s']==k),np.median([x['cen']/max(x['bor'],1e-6) for x in R if x['s']==k])))
