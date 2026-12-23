import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *; from foxv4 import Fox; from goatlib import *
exec(open("/home/claude/shoe/rimfn.py").read())
s=setup(1500,800,6,exposure=.2); night_world(k=1.); snowground(); 
def P(n,h,x,y=0,by="z"): Prop(n,h,by).add((x,y,0))
g=Goat(2.6,(-3.3,1.2,0)); fx=Fox((-1.9,0,0)); fx.pose(1); P("cartoon-santa-claus",1.6,-.7); P("cartoon-gingerbread-man",1.4,.5); P("sightseeing-tour-helicopter",1.8,2.0,1.,"max"); P("vintage-classic-car",2.,4.1,.6,"max"); P("black-crow",.7,1.4,-.6); P("wooden-longbow",1.2,3.,-.4); P("archery-arrow",.9,3.5,-.6,"max"); P("marshmallow",.35,2.2,-.9); P("security-surveillance-camera",.6,4.4,-.8); P("cartoon-security-guard",1.6,5.2,.3)
rim(1.4); light("AREA",(-2.5,-6,4.6),1100,(1.,.85,.66),2.4,(0,0,1)); s.camera=camera((.9,-11,2.4),(.9,0,1.25),42); s.render.filepath="/home/claude/shoe/g1.jpg"; bpy.ops.render.render(write_still=True)
