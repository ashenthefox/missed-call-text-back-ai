import bpy,numpy as np,math,sys,json,os
from mathutils import Matrix,Vector
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rad=math.radians; T=Matrix.Translation; R=lambda a,ax:Matrix.Rotation(rad(a),4,ax)
MC={}
def mat(p,rough=.8):
    if p in MC: return MC[p]
    M=bpy.data.materials.new(p); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); t.interpolation='Closest'; nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25; MC[p]=M; return M
def sbox(m,TW,TH,u,v,w,h,d,M,inf=0,mir=False):
    x,y,z=w/2+inf,d/2+inf,h/2+inf; w_,h_,d_=round(w),round(h),round(d)
    F=[([(-x,-y,z),(x,-y,z),(x,-y,-z),(-x,-y,-z)],(u+d,v+d,w,h)),([(-x,y,z),(-x,-y,z),(-x,-y,-z),(-x,y,-z)],(u,v+d,d,h)),([(x,-y,z),(x,y,z),(x,y,-z),(x,-y,-z)],(u+d+w,v+d,d,h)),([(x,y,z),(-x,y,z),(-x,y,-z),(x,y,-z)],(u+2*d+w,v+d,w,h)),([(-x,y,z),(x,y,z),(x,-y,z),(-x,-y,z)],(u+d,v,w,d)),([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z)],(u+d+w,v,w,d))]
    V=[];P=[];UV=[]
    for q,(a,b,cw,ch) in F:
        k=len(V); V+=[tuple(M@Vector(p)) for p in q]; P.append((k,k+1,k+2,k+3)); e=.02; c=[((a+e)/TW,1-(b+e)/TH),((a+cw-e)/TW,1-(b+e)/TH),((a+cw-e)/TW,1-(b+ch-e)/TH),((a+e)/TW,1-(b+ch-e)/TH)]; UV+=[c[1],c[0],c[3],c[2]] if mir else c
    me=bpy.data.meshes.new('p'); me.from_pydata(V,[],P); l=me.uv_layers.new()
    for i,c in enumerate(UV): l.data[i].uv=c
    me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('p',me))
def sprite(m,px,n,M,s):
    V=[];P=[];UV=[]
    for j in range(n):
        for i in range(n):
            if px[j][i]<1: continue
            for z in(-.5,.5):
                k=len(V); V+=[tuple(M@Vector(((i+a-n/2)*s,z*s*1.1,(n/2-j-b)*s))) for a,b in((0,0),(1,0),(1,1),(0,1))]; P.append((k,k+1,k+2,k+3)); UV+=[((i+.5)/n,1-(j+.5)/n)]*4
            for (a0,b0),(a1,b1) in(((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))):
                k=len(V); V+=[tuple(M@Vector(((i+a-n/2)*s,z*s*1.1,(n/2-j-b)*s))) for a,b,z in((a0,b0,-.5),(a1,b1,-.5),(a1,b1,.5),(a0,b0,.5))]; P.append((k,k+1,k+2,k+3)); UV+=[((i+.5)/n,1-(j+.5)/n)]*4
    me=bpy.data.meshes.new('s'); me.from_pydata(V,[],P); l=me.uv_layers.new()
    for i,c in enumerate(UV): l.data[i].uv=c
    me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('s',me))
D=json.load(open('/home/claude/skins/cast.json'))
for c in D:
    m=mat(c['skin']); sl=c['slim']; aw=3 if sl else 4; r=T(tuple(c['pos']))@R(c.get('yaw',0),'Z'); ar=c.get('armor')
    A=mat(ar,.45) if ar else None; ra,la=c.get('ra',18),c.get('la',10)
    B=[(16,16,16,32,8,12,4,(0,0,18),Matrix(),(0,0,0)),(0,16,0,32,4,12,4,(-2,0,12),Matrix(),(0,0,-6)),(16,48,0,48,4,12,4,(2,0,12),Matrix(),(0,0,-6)),(40,16,40,32,aw,12,4,(-4-aw/2,0,22),R(-ra,'X'),(0,0,-4)),(32,48,48,48,aw,12,4,(4+aw/2,0,22),R(-la,'X'),(0,0,-4)),(0,0,32,0,8,8,8,(0,0,24),R(c.get('tilt',0),'Y'),(0,0,4))]
    for k,(u,v,ou,ov,w,h,d,p,q,o) in enumerate(B):
        M=r@T(p)@q@T(o); sbox(m,64,64,u,v,w,h,d,M); sbox(m,64,64,ou,ov,w,h,d,M,.5 if k==5 else .27)
        if A:
            if k==0 and 'c' in c['show']: sbox(A,64,32,16,16,8,12,4,M,1.01)
            if k in(1,2) and 'f' in c['show']: sbox(A,64,32,0,16,4,12,4,M,.9,k==2)
            if k in(3,4) and 'c' in c['show']: sbox(A,64,32,40,16,4,12,4,M,1.0,k==4)
            if k==5 and 'h' in c['show']: sbox(A,64,32,0,0,8,8,8,M,1.0)
    if c.get('item'):
        px=json.load(open(c['item']+'.json')); n=len(px); hand=r@T((-4-aw/2,0,22))@R(-ra,'X')@T((0,-1.2,-9.6))
        sprite(mat(c['item'],.4),px,n,hand@T((0,-c.get('fw',4.6),c.get('up',4.4)))@R(c.get('iz',28),'Z')@R(c.get('roll',0),'Y'),c.get('s',.85))
    if c.get('shield'): sbox(mat(c['shield'],.6),28,24,0,0,12,22,1,r@T((4+aw/2+3.6,-2.6,12.5))@R(-38,'Z'))
sm=bpy.data.materials.new('step'); sm.use_nodes=True; nt=sm.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/skins/stone.png'); t.interpolation='Closest'; co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/16,)*3; nt.links.new(co.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); t.projection='BOX'; nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95
for y0,y1,z in((-46,12,0),(12,38,21),(38,64,42)):
    x=600; V=[(-x,y0,z),(x,y0,z),(x,y1,z),(-x,y1,z),(-x,y0,z-24),(x,y0,z-24)]; me=bpy.data.meshes.new('g'); me.from_pydata(V,[],[(0,1,2,3),(4,5,1,0)]); me.materials.append(sm); sc.collection.objects.link(bpy.data.objects.new('g',me))
sun=bpy.data.lights.new('s','SUN'); sun.energy=3.3; sun.angle=.03; sun.color=(1,.95,.86); so=bpy.data.objects.new('s',sun); so.rotation_euler=(rad(44),rad(-12),rad(-26)); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.66,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.85
cam=bpy.data.cameras.new('c'); cam.clip_end=5000; ob=bpy.data.objects.new('c',cam); sc.collection.objects.link(ob); sc.camera=ob; ob.location=(0,-330,62); ob.rotation_euler=(Vector((0,14,34))-ob.location).to_track_quat('-Z','Y').to_euler(); cam.lens=56
sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.cycles.transparent_max_bounces=10; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
