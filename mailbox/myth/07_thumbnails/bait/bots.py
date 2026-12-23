import bpy,numpy as np,math,sys
from mathutils import Matrix,Vector,Euler
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rng=np.random.default_rng(11); rad=math.radians
img=bpy.data.images.load('/home/claude/thumb/dia/skin.png')
def skinmat():
    M=bpy.data.materials.new('skin'); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
    g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=.86; nt.links.new(t.outputs[0],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.2
    s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0],s.inputs[0]); a=nt.nodes.new('ShaderNodeMath'); a.operation='SUBTRACT'; nt.links.new(s.outputs[1],a.inputs[0]); nt.links.new(s.outputs[0],a.inputs[1])
    w=nt.nodes.new('ShaderNodeMath'); w.operation='GREATER_THAN'; nt.links.new(s.outputs[2],w.inputs[0]); w.inputs[1].default_value=.8
    m=nt.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; nt.links.new(a.outputs[0],m.inputs[0]); m.inputs[1].default_value=9; nt.links.new(w.outputs[0],m.inputs[2]); nt.links.new(t.outputs[0],b.inputs['Emission Color']); nt.links.new(m.outputs[0],b.inputs['Emission Strength']); return M
SM=skinmat()
def sbox(u,v,w,h,d,M,inf=0,name='p'):
    x,y,z=w/2+inf,d/2+inf,h/2+inf
    F=[([(-x,-y,z),(x,-y,z),(x,-y,-z),(-x,-y,-z)],(u+d,v+d,w,h)),([(-x,y,z),(-x,-y,z),(-x,-y,-z),(-x,y,-z)],(u,v+d,d,h)),([(x,-y,z),(x,y,z),(x,y,-z),(x,-y,-z)],(u+d+w,v+d,d,h)),([(x,y,z),(-x,y,z),(-x,y,-z),(x,y,-z)],(u+2*d+w,v+d,w,h)),([(-x,y,z),(x,y,z),(x,-y,z),(-x,-y,z)],(u+d,v,w,d)),([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z)],(u+d+w,v,w,d))]
    V=[];P=[];UV=[]
    for q,(a,b,cw,ch) in F: k=len(V); V+=[tuple(M@Vector(p)) for p in q]; P.append((k,k+1,k+2,k+3)); e=.02; UV+=[((a+e)/64,1-(b+e)/64),((a+cw-e)/64,1-(b+e)/64),((a+cw-e)/64,1-(b+ch-e)/64),((a+e)/64,1-(b+ch-e)/64)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],P); l=me.uv_layers.new(); 
    for i,c in enumerate(UV): l.data[i].uv=c
    me.materials.append(SM); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
T=Matrix.Translation; R=lambda a,ax:Matrix.Rotation(rad(a),4,ax)
SUN,WORLD=2.4,.9
cube=[(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; fc=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
lin=lambda c:tuple(((v/255/12.92) if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c); hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4)); B={}
def box(m,M,h,col): B.setdefault(m,[]).append((M,h,lin(hx(col))))
SH=['e23b3b','2f7de0','35c46a','f2a51f','b14be0','20c5d6','f06fb0','f5f5f5']; SK=['f0c39a','c98a5c','8a5a3a','ffd9b5']
def bot(M,s,k):
    M=M@Matrix.Scale(s,4); c=SH[k%8]; p=SK[(k*5)%4]; b=lambda m,t,h,col,r=Matrix():box(m,M@T(t)@r,h,col)
    b('bot',(0,0,18),(4,2,6),c); b('bot',(-2,0,6),(1.95,2,6),'2b3a8c'); b('bot',(2,0,6),(1.95,2,6),'24307a'); b('bot',(0,0,28),(4,4,4),p); b('bot',(0,.3,31.2),(4.2,4.2,1.2),('3a2416','111111','c9882a')[k%3])
    for sx in(-1,1): b('bot',(sx*6.2+sx*1.5,0,27),(2,2,6),p,R(sx*18,'Y')); b('eye',(sx*2,-4.1,28.6),(1.25,.2,1.2),'ffffff'); b('ink',(sx*2,-4.35,28.3),(.55,.15,.6),'050505')
    b('ink',(0,-4.2,25.6),(1.3,.2,1.1),'3a0505')

import random; rr=random.Random(9)
for i in range(12):
    X=(i%6-2.5)*34; Z=22-(i//6)*44
    bot(T((X,0,Z-16))@R(rr.uniform(-26,26),'Z')@R(rr.uniform(-9,9),'Y'),1.0,i)
MAT=dict(wood=(.8,0,0),iron=(.34,.35,.03),bot=(.6,0,.05),eye=(.4,0,1.2),ink=(.9,0,0))
for m,L_ in B.items():
    V=[];F=[];C=[]
    for i,(M,h,col) in enumerate(L_): V+=[tuple(M@Vector((a*h[0],b*h[1],c*h[2]))) for a,b,c in cube]; F+=[tuple(8*i+q for q in f) for f in fc]; C+=[(*col,1)]*24
    me=bpy.data.meshes.new(m); me.from_pydata(V,[],F); at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); at.data.foreach_set('color',np.array(C,np.float32).ravel()); M=bpy.data.materials.new(m); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value,b.inputs['Metallic'].default_value,e=MAT[m]
    if e: nt.links.new(a.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=e
    me.materials.append(M); o=bpy.data.objects.new(m,me); sc.collection.objects.link(o)
def area(p,t,e,s,c): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)

sun=bpy.data.lights.new('s','SUN'); sun.energy=SUN; sun.angle=.05; sun.color=(1,.96,.88); so=bpy.data.objects.new('s',sun); so.rotation_euler=(rad(42),rad(-20),rad(-24)); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=WORLD

area((0,-140,30),(0,0,0),260000,70,(1,1,1))
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=204; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,-200,0); co.rotation_euler=(rad(90),0,0)
sc.render.engine='CYCLES'; sc.render.film_transparent=True; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=12; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
