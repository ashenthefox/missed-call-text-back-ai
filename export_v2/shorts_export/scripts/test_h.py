import sys, math; sys.path.insert(0,"/home/claude/work/scripts")
import zshorts as z, zh, bpy
W,H=int(sys.argv[1]),int(sys.argv[2])
s=z.reset(W,H,fps=30,samples=6); z.look(s,mblur=False); s.cycles.denoising_quality="FAST"; s.cycles.denoising_input_passes="RGB"
z.sky(z.ph_hdri("abandoned_parking"),strength=0.7); z.sun(elev=18,azim=205,strength=4.5,color=(1,0.82,0.6),angle=2.5)
z.ground(z.ph_tex("asphalt_02"),size=300,tile=120)
hs=[zh.hydrant(c,(x,0,0),rot_z=0) for c,x in (("blue",0),("green",1.2),("orange",2.4),("red",3.6))]
zh.glow(hs[0],(4,8,14))
for o in zh._desc(hs[0]['root']):
    if o.type=='MESH' and '_aged' not in o.name: print('OBJ',o.name,[round(v,2) for v in (min(v[2] for v in o.bound_box),max(v[2] for v in o.bound_box))], tuple(round(c,2) for c in o.location))
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera=cam
cam.data.lens=40; cam.location=(1.8,-4.2,0.9); cam.rotation_euler=(math.radians(90),0,0)
for f,name in ((1,"a"),(8,"b")):
    s.frame_set(f); s.render.filepath=f"/home/claude/work/out/th_{name}.png"; bpy.ops.render.render(write_still=True)
