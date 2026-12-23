import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *; from manv4 import OldMan
s=setup(1600,800,6,exposure=.2); night_world(k=.8); ground(); sh=Shoes()
def rim(k=1.): light("AREA", (2.4, 2.6, 3.0), 260 * k, (.36, .50, 1.), 1.8, (0, 0, .9)); light("AREA", (-2.6, 2.2, 2.4), 150 * k, (.80, .30, 1.), 1.6, (0, 0, .9))
V_=[dict(arm={-1:(-128,26,0),1:(-128,-26,0)},fore={-1:(-34,0,-20),1:(-34,0,20)}), dict(arm={-1:(-62,-4,0),1:(-62,4,0)},fore={-1:(-75,0,30),1:(-75,0,-30)}), dict(arm={-1:(-30,38,0),1:(-30,-38,0)},fore={-1:(-40,10,0),1:(-40,-10,0)}), dict(arm={-1:(-85,8,0),1:(-85,-8,0)},fore={-1:(-62,0,16),1:(-62,0,-16)}), dict(arm={-1:(-14,22,0),1:(-14,-22,0)},fore={-1:(-20,0,0),1:(-20,0,0)})]
for i,p in enumerate(V_): m=OldMan((-2.5+1.25*i,0,0),0,sh); m.pose(1,bend=(-4,0,0),head=(-7,0,0),brow=1.3,shock=1.,**p); m.torch.scale=(.001,)*3
rim(1.5); light("AREA",(.8,-4.4,1.6),460,(1.,.80,.55),1.6,(0,0,1.6)); s.camera=camera((0,-8,1.6),(0,0,1.45),44); s.render.filepath="/home/claude/shoe/chk8.jpg"; bpy.ops.render.render(write_still=True)
