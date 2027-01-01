"""Finite-eye reciprocal ray check on actual illustrative cabin dimensions.
All coordinates relative to mirror front center; y is depth, z height, x width.
Not an exact real vehicle/headlight distance model.
"""
from math import sin,cos,sqrt
import optics_model as O
EYE=(0.,-5.8,0.);WIDTH=2.3;SOURCE_Y=-15.665;LAMPS=[(-1.22,0.),(1.22,0.)];LAMP_W=.64;LAMP_H=.27

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return sqrt(dot(a,a))
def unit(a):return scale(a,1/norm(a))
def rot(p,t):return (p[0],p[1]*cos(t)-p[2]*sin(t),p[1]*sin(t)+p[2]*cos(t))
def ray_plane(p,d,o,n):
 z=dot(sub(o,p),n)/dot(d,n);return None if z< -1e-9 else add(p,scale(d,max(0,z)))
def reflect(d,n):return sub(d,scale(n,2*dot(d,n)))
def refract(d,n,n1,n2):
 c=dot(d,n);assert c>=-1e-9;v=scale(sub(d,scale(n,c)),n1/n2);q=1-dot(v,v);return None if q<0 else add(v,scale(n,sqrt(q)))
def face_valid(p,t):
 q=rot(p,-t);return abs(q[0])<=WIDTH/2+1e-9 and abs(q[2])<=O.HALF+1e-9

def dist_lamps(q):
 if q is None:return float('inf')
 return min(sqrt(max(abs(q[0]-a)-LAMP_W/2,0)**2+max(abs(q[2]-b)-LAMP_H/2,0)**2) for a,b in LAMPS)
def trace_eye(t,x,z):
 nf=rot((0,1,0),t);nb=rot((0,1,0),t+O.BETA);bo=rot((0,O.THICK,0),t);f=rot((x,0,z),t);inc=unit(sub(f,EYE));weak=reflect(inc,nf);wk=ray_plane(f,weak,(0,SOURCE_Y,0),(0,1,0));di=refract(inc,nf,1,O.N);b=ray_plane(f,di,bo,nb)
 if b is None or not face_valid(b,t):return wk,None
 ib=reflect(di,nb);ex=ray_plane(b,ib,(0,0,0),nf)
 if ex is None or not face_valid(ex,t):return wk,None
 st=refract(ib,scale(nf,-1),O.N,1);return wk,ray_plane(ex,st,(0,SOURCE_Y,0),(0,1,0)) if st else None

def verify():
 rows=[]
 for mode,t in [('day',O.DAY),('night',O.NIGHT)]:
  hits={'weak':0,'strong':0};min_dist={'weak':1e9,'strong':1e9};valid={'weak':0,'strong':0}
  for j in range(101):
   for k in range(51):
    x=-WIDTH/2+WIDTH*j/100;z=-O.HALF+2*O.HALF*k/50;w,s=trace_eye(t,x,z)
    for n,q in [('weak',w),('strong',s)]:
     if q is None:continue
     valid[n]+=1;d=dist_lamps(q);min_dist[n]=min(min_dist[n],d);hits[n]+=d<1e-9
  rows.append({'mode':mode,'rays_sampled':5151,'valid':valid,'lamp_rectangle_hits':hits,'minimum_miss_distance':min_dist})
 assert rows[0]['lamp_rectangle_hits']['strong']>0 and rows[1]['lamp_rectangle_hits']['weak']>0 and rows[1]['lamp_rectangle_hits']['strong']==0 and rows[1]['minimum_miss_distance']['strong']>.05,rows
 return {'status':'INDEPENDENT_FINITE_EYE_RECIPROCAL_RAY_APERTURE_TEST','actual_illustrative_scene_parameters':{'eye':EYE,'mirror_width':WIDTH,'front_half_height':O.HALF,'rear_lamp_front_plane':SOURCE_Y,'lamp_centers':LAMPS,'lamp_width':LAMP_W,'lamp_height':LAMP_H},'rows':rows,'limits':'Finite grid not continuous mathematical guarantee; primary first-order paths only. Native actual lighting control separately measured.'}
if __name__=='__main__':
 import json;print(json.dumps(verify(),indent=2))
