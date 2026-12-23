import bpy,numpy as np,math,sys
from mathutils import Vector
OUT=sys.argv[4]; W,H=1280,720; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rad=math.radians
# centre line in screen pixels (x,y) + how far it comes toward us (z), and half width: throat -> over the lip -> out at the viewer
K=np.array([[800,392,-190,112],[846,442,-90,130],[908,494,30,144],[984,540,130,154],[1056,580,205,163],[1112,612,235,166]],float)
tk=np.linspace(0,1,len(K)); 
def cr(t):
    i=min(int(t*(len(K)-1)),len(K)-2); f=t*(len(K)-1)-i; p=[K[max(i-1,0)],K[i],K[i+1],K[min(i+2,len(K)-1)]]; return .5*((2*p[1])+(-p[0]+p[2])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(-p[0]+3*p[1]-3*p[2]+p[3])*f**3)
N,M=150,97; P=np.array([cr(t) for t in np.linspace(0,1,N)]); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1)
# rounded tip: extra rows past the end
R=P[-1,3]; e=np.linspace(0,1,46)[1:]; ex=np.sin(e*np.pi/2)*R*.72; ew=np.sqrt(np.clip(1-(ex/(R*.72))**2,0,1))*R
P=np.vstack([P,np.column_stack([P[-1,0]+d[-1,0]*ex,P[-1,1]+d[-1,1]*ex,P[-1,2]-70*(ex/(R*.72))**2,np.maximum(ew,1.5)])]); n=np.vstack([n,np.repeat(n[-1:],len(e),0)]); N=len(P)
s=np.linspace(-1,1,M); V=[];C=[]; al=np.concatenate([np.linspace(0,1,150),np.ones(len(e))])
for i in range(N):
    w=P[i,3]; tip=max(0,(i-150)/len(e)); th=62*(1-.25*tip)*min(1,w/60)
    for q in s:
        z=P[i,2]+th*(1-abs(q)**2.6)**.55-46*math.exp(-(q/.085)**2)*(1-tip**2)*min(1,w/90)+9*math.exp(-((abs(q)-.45)/.22)**2)
        x=P[i,0]+n[i,0]*q*w; y=P[i,1]+n[i,1]*q*w; V.append((x/100,-y/100,z/100)); g=.16+.84*np.clip((al[i]-.02)/.42,0,1); C.append(g*(1-.50*math.exp(-(q/.07)**2)))
F=[(i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j) for i in range(N-1) for j in range(M-1)]
me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.array([[c,c,c,1] for c in C],np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o)
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; A=nt.nodes.new
vc=A('ShaderNodeVertexColor'); vc.layer_name='Col'; tc=A('ShaderNodeTexCoord'); no=A('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],no.inputs['Vector'])
cr_=A('ShaderNodeValToRGB'); cr_.color_ramp.elements[0].position=.3; cr_.color_ramp.elements[0].color=(.48,.02,.035,1); cr_.color_ramp.elements[1].position=.72; cr_.color_ramp.elements[1].color=(.80,.075,.10,1); nt.links.new(no.outputs['Fac'],cr_.inputs[0])
mx=A('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(cr_.outputs[0],mx.inputs[6]); nt.links.new(vc.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
vo=A('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=11; nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.42; bp.inputs['Distance'].default_value=.05; bp.invert=True; nt.links.new(vo.outputs['Distance'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
b.inputs['Roughness'].default_value=.27; b.inputs['Specular IOR Level'].default_value=.75; b.inputs['Coat Weight'].default_value=.5; b.inputs['Coat Roughness'].default_value=.12
me.materials.append(m)
def area(p,t,e_,s_,c): l=bpy.data.lights.new('l','AREA'); l.energy=e_; l.size=s_; l.color=c; a=bpy.data.objects.new('l',l); a.location=p; a.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(a)
area((12,2,11),(10,-6,0),1150,3,(1,.96,.9)); area((4,-3,9),(10,-6,0),420,3,(1,.85,.8)); area((15,-10,5),(10.5,-6,1),420,2.5,(.8,.88,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.7,.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=12.8; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(6.4,-3.6,20)
sc.render.engine='CYCLES'; sc.render.film_transparent=True; sc.cycles.samples=int(sys.argv[3]); sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
