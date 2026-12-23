import sys; sys.path.insert(0,"/home/claude/shoe"); import os; os.environ["FOX_GEN"]="/home/claude/shoe/gen2"; from world import *
s=setup(1500,700,10,exposure=.6); night_world(top=(.4,.4,.45),mid=(.4,.4,.45),low=(.4,.4,.45),stars=False); sk=mat("skin2",vcol="vcol",rough=.7)
for i,a in enumerate((0,45,90,180)): r=empty("r",(-2.4+1.6*i,0,0)); r.rotation_euler=(0,0,D2R(a)); npz_obj("fox-mascot-character",sk,r,fur=False)
light("AREA",(-2.5,-4,3.2),400,(1,1,1),2,(0,0,1)); s.camera=camera((0,-8,1.0),(0,0,.95),42); s.render.filepath="/home/claude/shoe/view.jpg"; bpy.ops.render.render(write_still=True)
