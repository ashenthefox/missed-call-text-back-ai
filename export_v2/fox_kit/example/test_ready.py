import sys; sys.path.insert(0,"/home/claude/fox_kit"); from world import *; from foxv4 import Fox; from ready import *
s=setup(1400,700,6,exposure=.25); night_world(k=1.); ground(); grass((-4,4,-2.2,2)); fx=Fox((-2.6,0,0)); fx.pose(1,eye="shock"); pc=Prop("round-parachute",1.1); ct=Prop("orange-tabby-cat",.6); kt=Prop("cute-kitten",.6)
for i in range(5): x=-1.6+.95*i; z=1.5+.35*(i%2); pc.add((x,1.2,z+.55)); (ct if i%2 else kt).add((x,1.2,z),(0,D2R(8*(-1)**i),D2R(15*i-30)))
Prop("low-poly-cargo-plane",2.2,"max").add((2.6,3,3.1),(0,0,D2R(-60)))
for i,(n,h,k,hd) in enumerate((("orange-tabby-cat",.95,.42,(0,14,20)),("cartoon-octopus",1.2,.40,(0,-10,0)),("emu-bird",1.9,.55,(0,0,25)),("pet-ferret",.9,.5,(8,0,-20)),("cartoon-soldier-character",1.8,.62,(0,8,15)))): t=Toy(n,h,k,loc=(-1.35+1.15*i,0,0)); t.pose(1,head=hd,sq=1.05)
rim(1.2) if "rim" in globals() else None
light("AREA",(-2.5,-5,3.6),560,(1.,.9,.76),2.2,(0,0,.9)); light("AREA",(4,3,3.4),500,(.36,.50,1.),2,(0,0,.9)); s.camera=camera((0,-8.6,1.7),(0,0,1.45),40); s.render.filepath="/home/claude/fox_kit/ready.jpg"; bpy.ops.render.render(write_still=True)
