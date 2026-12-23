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
SUN,WORLD=3.4,1.1
root=T((0,0,0))@R(-9,'Z')
def limb(u,v,ov,w,h,d,piv,rot,off): M=root@T(piv)@rot@T(off); sbox(u,v,w,h,d,M); sbox(ov[0],ov[1],w,h,d,M,.28)
limb(16,16,(16,32),8,12,4,(0,0,18),Matrix(),(0,0,0))
limb(0,16,(0,32),4,12,4,(-2,0,12),Matrix(),(0,0,-6)); limb(16,48,(0,48),4,12,4,(2,0,12),Matrix(),(0,0,-6))
HM=root@T((0,0,24))@R(6,'Z')@R(-11,'Y')@R(9,'X'); sbox(0,0,8,8,8,HM@T((0,0,4))); sbox(32,0,8,8,8,HM@T((0,0,4)),.5)
# his right arm reaches for the camera, the left one hangs relaxed
AR=T((-6.4,0,21.6))@R(-20,'Z')@R(-79,'X')@Matrix.Scale(1.75,4,(0,0,1))
sbox(40,16,4,12,4,root@AR@T((0,0,-4))); sbox(40,32,4,12,4,root@AR@T((0,0,-4)),.28)
AL=T((6,0,22))@R(-12,'Y'); sbox(32,48,4,12,4,root@AL@T((0,0,-4))); sbox(48,48,4,12,4,root@AL@T((0,0,-4)),.28)
dm=bpy.data.materials.new('d'); dm.use_nodes=True; dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.018,.018,.022,1); dm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
for M_ in (AR,AL):
    bpy.ops.mesh.primitive_cube_add(size=1); o_=bpy.context.object; o_.matrix_world=root@M_@T((0,0,-4))@Matrix.Diagonal((3.9,3.9,11.9,1)); o_.data.materials.append(dm)
def area(p,t,e,s,c): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)

sun=bpy.data.lights.new('s','SUN'); sun.energy=SUN; sun.angle=.05; sun.color=(1,.96,.88); so=bpy.data.objects.new('s',sun); so.rotation_euler=(rad(42),rad(-20),rad(-24)); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.76,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=WORLD

area((6,-34,40),(0,0,26),9000,14,(1,1,1)); area((-26,16,34),(0,0,24),16000,8,(1,.55,.5)); area((26,16,34),(0,0,24),16000,8,(1,.55,.5))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(-1.0,-25,29); co.rotation_euler=(Vector((-1.5,0,22.5))-co.location).to_track_quat('-Z','Y').to_euler(); cam.sensor_width=36; cam.lens=25
sc.render.engine='CYCLES'; sc.render.film_transparent=True; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=12; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
