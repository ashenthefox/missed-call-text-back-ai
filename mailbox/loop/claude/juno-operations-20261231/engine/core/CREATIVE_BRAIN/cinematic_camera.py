"""Juno reusable motivated perspective camera.
No native engine patch in place. Intended for the project's actual bpy5.3
runtime. Build camera routes from shot-specific physics and story targets.
The director remains responsible for readable composition; telemetry is proof
of executed camera animation, not a replacement for a visual standard.
"""
from dataclasses import dataclass,asdict
import math
from typing import Sequence
Vec=tuple[float,float,float]
def vec(v:Sequence[float])->Vec:
 if len(v)!=3 or not all(math.isfinite(float(x)) for x in v):raise ValueError('nonfinite or non-3D camera vector')
 return tuple(map(float,v))
def dist(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def interp(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def ease(u,kind):
 u=min(1.,max(0.,float(u)))
 if kind=='smooth':return u*u*(3-2*u)
 if kind=='linear':return u
 if kind=='accelerate':return u**3
 if kind=='decelerate':return 1-(1-u)**3
 raise ValueError(kind)
@dataclass(frozen=True)
class Key:
 t:float
 position:Vec
 target:Vec
 lens:float=35.
 roll:float=0.
 fstop:float=6.
 ease_to:str='smooth'
 def __post_init__(self):
  object.__setattr__(self,'position',vec(self.position));object.__setattr__(self,'target',vec(self.target))
  if not all(math.isfinite(float(x)) for x in (self.t,self.lens,self.roll,self.fstop)):raise ValueError('nonfinite camera values')
  if not 0<=self.t<=1 or not 18<=self.lens<=85 or not 2<=self.fstop<=22 or abs(self.roll)>15:raise ValueError('camera bounds')
  if dist(self.position,self.target)<.10:raise ValueError('camera target coincides with lens')
  ease(.5,self.ease_to)
@dataclass(frozen=True)
class Route:
 purpose:str
 keys:tuple[Key,...]
 mode:str='perspective'
 def __post_init__(self):
  if not self.purpose.strip():raise ValueError('camera must have a narrative purpose')
  if self.mode!='perspective':raise ValueError('use an explicitly isolated diagram for orthographic')
  if len(self.keys)<2 or self.keys[0].t!=0 or self.keys[-1].t!=1:raise ValueError('route must span complete shot')
  if any(a.t>=b.t for a,b in zip(self.keys,self.keys[1:])):raise ValueError('key time must increase strictly')
  if all(dist(a.position,b.position)<1e-6 and dist(a.target,b.target)<1e-6 for a,b in zip(self.keys,self.keys[1:])):raise ValueError('static camera is not a cinematic route')
 def sample(self,u):
  u=min(1.,max(0.,float(u)))
  for a,b in zip(self.keys,self.keys[1:]):
   if a.t<=u<=b.t:
    g=ease((u-a.t)/(b.t-a.t),b.ease_to)
    return Key(u,interp(a.position,b.position,g),interp(a.target,b.target,g),a.lens+(b.lens-a.lens)*g,a.roll+(b.roll-a.roll)*g,a.fstop+(b.fstop-a.fstop)*g)
  return self.keys[-1]
 def telemetry(self,frames=31):
  if frames<2:raise ValueError(frames)
  pts=[self.sample(i/(frames-1)) for i in range(frames)]
  motion=sum(dist(a.position,b.position) for a,b in zip(pts,pts[1:]))
  def direction(k):
   d=dist(k.position,k.target);return tuple((b-a)/d for a,b in zip(k.position,k.target))
  a,b=direction(pts[0]),direction(pts[-1]);angle=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))))))
  return {'purpose':self.purpose,'mode':self.mode,'translation_path':motion,'begin_end_view_angle_deg':angle,'start':asdict(pts[0]),'end':asdict(pts[-1]),'lens_range':[min(k.lens for k in pts),max(k.lens for k in pts)],'sample_count':frames}
def apply_native(scene,route,frame_start,frame_end,focus=True):
 import bpy
 from mathutils import Vector,Quaternion
 if frame_end<=frame_start:raise ValueError('empty shot')
 d=bpy.data.cameras.new('cinema: '+route.purpose);d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_start=.025;d.type='PERSP';d.dof.use_dof=focus
 c=bpy.data.objects.new('cinema: '+route.purpose,d);scene.collection.objects.link(c);c.rotation_mode='QUATERNION'
 for f in range(frame_start,frame_end+1):
  q=route.sample((f-frame_start)/(frame_end-frame_start));p,t=Vector(q.position),Vector(q.target)
  c.location=p;c.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(q.roll))
  d.lens=q.lens;d.dof.focus_distance=(t-p).length;d.dof.aperture_fstop=q.fstop
  for path in ('location','rotation_quaternion'):c.keyframe_insert(path,frame=f)
  for path in ('lens','dof.focus_distance','dof.aperture_fstop'):d.keyframe_insert(path,frame=f)
 scene.camera=c
 return c
