import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *; from manv4 import OldMan, MS
s=setup(1500,750,8,exposure=.2); night_world(k=1.6); sh=Shoes(); P=dict(arm={-1:(-85,8,0),1:(-85,-8,0)},fore={-1:(-62,0,16),1:(-62,0,-16)}); P2=dict(arm={-1:(-48,0,-16),1:(20,-5,0)},fore={-1:(-26,0,0),1:(-18,0,0)})
m=OldMan((-.75,0,0),0,sh); m.pose(1,brow=1.3,shock=1.,**P); m.torch.scale=(.001,)*3
m2=OldMan((.95,0,0),0,sh); m2.pose(1,brow=-.4,**P2); m2.torch.scale=(.001,)*3
light("AREA",(0,-4.4,2.6),460,(1.,.9,.8),1.6,(0,0,1.4)); s.camera=camera((-.1,-4.2,1.6),(-.1,0,1.25),42); s.render.filepath="/home/claude/shoe/chk10.jpg"; bpy.ops.render.render(write_still=True)
