import sys; sys.path.insert(0,"/home/claude/shoe"); import os; os.environ["FOX_GEN"]="/home/claude/shoe/gen2"; from world import *
s=setup(1400,760,16,exposure=.35); night_world(k=1.0); ground(); sk=mat("skin2",vcol="vcol",rough=.7); fm=furmat("f2",2.2,.42)
for i,n in enumerate(("anthro-fox-character","anthro-wolf-character","fox-mascot-character","cartoon-fox")): r=empty("r",(-2.1+1.4*i,0,0)); r.rotation_euler=(0,0,D2R(-14)); npz_obj(n,sk,r,fm=fm)
light("AREA",(-2.5,-4,3.2),420,(1.,.84,.62),1.6,(0,0,1)); light("AREA",(3.6,3.0,3.4),700,(.36,.50,1.),2,(0,0,1)); light("AREA",(-3.8,2.6,3.0),420,(.8,.3,1.),2,(0,0,1)); light("AREA",(2.5,-3.5,1.2),110,(.6,.7,1.),1.5,(0,0,1))
s.camera=camera((0,-7.2,1.25),(0,0,1.0),46); s.render.filepath="/home/claude/shoe/cmp4.jpg"; bpy.ops.render.render(write_still=True)
