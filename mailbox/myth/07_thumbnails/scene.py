import bpy,numpy as np,math,sys
from mathutils import Matrix,Vector,Euler
W,H,SPP,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rng=np.random.default_rng(4)
lin=lambda c:tuple(((v/255/12.92) if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c)
hx=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
B={}   # material -> list of (matrix, half, colour)
def box(m,c,h,col,rot=(0,0,0),par=None):
    M=Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4(); M=par@M if par else M; B.setdefault(m,[]).append((M,h,lin(hx(col)) if isinstance(col,str) else lin(col)))
def jit(col,a=9): c=np.array(hx(col),float); return tuple(np.clip(c+rng.normal(0,a),0,255))
# ---------- the grinning suit boss ----------
S='f3dfcc'; C=.5; nx,nz=20,18
zt=lambda u:4.75+1.75*u*u; zb=lambda u:.55+5.0*abs(u)**2.4
def inm(x,z): u=x/5; return abs(u)<.93 and zb(u)<z<zt(u)
for i in range(nx):
    for k in range(nz):
        x=-5+C*(i+.5); z=C*(k+.5)
        if inm(x,z): continue
        near=any(inm(x+a,z+b) for a in(-.5,0,.5) for b in(-.5,0,.5)); u=abs(x)/5; out=0; col=S
        if near: col='e08a78'; out=.10
        if .62<u<.97 and 5.6<z<7.1: col='ff9f8c'; out=.55-.35*abs(z-6.3)
        if u>.93 and z<5.2: out=-.15
        if z>8.4: out=-.18
        if 7.95<z<8.1 : pass
        c=jit(col,6); box('skin',(x,-3.25-out/2,z),(C/2,.75+out/2,C/2),c)
box('dark',(0,-1.2,3.6),(4.8,1.2,3.0),'1a0508'); box('skin',(0,1.2,4.5),(5,2.9,4.5),S)
for s in(-1,1): # jowls, ears
    box('soft',(s*5.35,-.9,2.5),(.95,2.3,2.45),'f0d6c2'); box('soft',(s*5.0,-1.3,.2),(1.3,2.0,1.0),'ecd0bc'); box('soft',(s*5.6,.6,6.1),(.5,.8,1.15),'d9b7a6')
box('soft',(0,-1.2,-.75),(4.9,2.2,.85),'e6c8b4'); box('soft',(0,-4.35,5.95),(.62,.62,.72),'f8cdb8'); box('soft',(-.62,-4.2,5.6),(.36,.42,.36),'e0b5a5'); box('soft',(.62,-4.2,5.6),(.36,.42,.36),'e0b5a5')
box('tongue',(0,-2.9,1.75),(1.9,.7,.55),'d6303c'); box('tongue',(0,-3.05,1.95),(1.2,.55,.55),'e8505a')
def teeth(n,f,up,hc,he,y):
    us=np.linspace(-.83,.83,n)
    for u in us:
        w=1.70*5/(n-1)/2*.95; hh=(hc+(he-hc)*abs(u)**1.4)/2; d=.02; sl=math.atan((f(u+d)-f(u-d))/(2*d*5)); n_=Vector((math.sin(sl),0,-math.cos(sl)))*(1 if up else -1); p=Vector((u*5,y+.35*u*u,f(u)))+n_*(hh-.08)
        R=(0,-sl,0); box('gold',p,(w,.42,hh),'ffb01c',R); M=Matrix.Translation(p)@Euler(R).to_matrix().to_4x4()
        for a in(-.46,.46):
            for b in((-.55,0,.55) if hh>.55 else(-.4,.4)): GEM.append((M@Matrix.Translation((a*w,-.42,b*hh)),min(w*.43,hh*.32)))
GEM=[]; teeth(8,zt,True,1.95,1.25,-3.85); teeth(7,zb,False,1.55,.95,-3.7)
for s in(-1,1): # eyes: smug, half shut
    box('eye',(s*2.35,-4.05,7.12),(1.15,.16,.5),'ffffff'); box('ink',(s*2.35+.28,-4.2,7.02),(.46,.1,.46),'140c10'); box('glint',(s*2.35+.08,-4.31,7.2),(.13,.04,.13),'ffffff')
    box('soft',(s*2.35,-4.2,7.52),(1.35,.36,.3),'f0c8b2',(0,s*.13,0)); box('soft',(s*2.35,-4.16,6.52),(1.25,.3,.2),'efbfa9',(0,-s*.1,0))
    box('ink',(s*2.5,-4.2,8.15+(.35 if s>0 else 0)),(1.35,.2,.2),'3a2620',(0,s*(.16 if s<0 else -.12),0))
SU='15161c'
box('suit',(0,.6,-6.2),(7.4,2.9,5.0),SU); box('suit',(0,.5,-1.7),(5.6,2.6,.7),SU)
for s in(-1,1): box('suit',(s*9.0,.5,-6.3),(1.75,2.6,5.1),SU); box('suit',(s*3.0,-2.5,-4.4),(1.5,.25,3.1),'23252e',(0,s*.42,0)); box('shirt',(s*1.35,-2.75,-2.0),(1.25,.3,.55),'f4f4f8',(0,s*.5,0))
box('shirt',(0,-2.35,-4.5),(1.7,.2,3),'f4f4f8'); box('tie',(0,-2.95,-2.35),(.6,.35,.55),'e01028'); box('tie',(0,-2.8,-5),(.8,.2,2.4),'e01028')
# ---------- Ashen, smug, hands on the boss's shoulders ----------
P=Matrix.Translation((.2,3.0,13.75))@Matrix.Scale(.88,4)@Euler((.02,.0,-.12)).to_matrix().to_4x4()@Matrix.Rotation(-.09,4,'Y'); c=.44
g=[[None]*16 for _ in range(16)]
for r in range(16):
    for q in range(16):
        m=min(q,15-q); col='2f2937'
        if m==7: col='7d7088'
        elif m in(3,4) and r<6: col='5f5470'
        elif m==0 or r==0: col='241f2b'
        if r>=12: col='262130'
        if m==7 and r>9: col='3b3345'
        g[r][q]=(col,0,'hood')
for q in range(2,7):
    for r in(8,9,10): 
        for Q in(q,15-q): g[r][Q]=('07070a',-.12,'ink')
for r in range(7,12):
    for Q in(1,14): g[r][Q]=('22e060',.1,'green')
for q in range(2,7):
    for Q in(q,15-q): g[11][Q]=('22e060',.1,'green')
for Q in(5,6,9,10):
    for r in(9,10): g[r][Q]=('ffffff',.04,'white')
for q in range(1,7):
    for Q in(q,15-q): g[7 if q<4 else 8][Q]=('4a4157',.42,'hood')   # lazy eyelids
for (r,Q) in((14,7),(14,8),(14,9),(13,10),(13,11),(12,12)): g[r][Q]=('ffffff',.06,'white')   # smirk
for r in range(16):
    for q in range(16):
        col,o,m=g[r][q]; cc=jit(col,5) if m=='hood' else col; box(m,(c*(q-7.5),-3.52-o/2,c*(7.5-r)),(c/2,.3+o/2,c/2),cc,par=P)
box('hood',(0,.2,0),(3.5,3.45,3.5),'2b2533',par=P)
for s in(-1,1):
    box('hood',(s*3.62,0,.4),(.16,3.3,2.9),'3a3345',par=P); box('hood',(s*1.65,-.4,3.72),(.5,2.6,.22),'5f5470',par=P)
box('hood',(0,-.4,3.75),(.44,2.9,.26),'7d7088',par=P)
box('suit',(0,3.6,6.9),(4.6,2.0,3.4),'14151b')
box('shirt',(0,1.45,9.5),(1.5,.2,1.1),'f6f7fb')
for s in(-1,1): box('shirt',(s*1.15,1.1,10.25),(1.05,.3,.5),'ffffff',(0,s*.55,0)); box('suit',(s*2.7,1.45,9.6),(1.25,.3,1.6),'262833',(0,s*.38,0))
box('emer',(0,.95,10.0),(.52,.35,.48),'16c060'); box('emer',(0,1.1,9.0),(.62,.2,.9),'16c060')
for s in(-1,1):
    a=Vector((s*5.3,3.2,9.3)); b=Vector((s*8.7,-.6,-.9)); d=b-a; R=d.to_track_quat('-Z','Y').to_euler(); mid=(a+b)/2
    box('suit',mid,(1.4,1.4,d.length/2),'14151b',R); M=Matrix.Translation(a)@R.to_matrix().to_4x4()
    for z,co,w in((-.1,'18c763',1.8),(-1.15,'12a552',1.7)): box('emer',(0,0,z),(w,w,.42),co,par=M)
    box('shirt',(0,0,-d.length+1.35),(1.5,1.5,.32),'ffffff',par=M)
    box('hood',b+Vector((0,-.3,.1)),(1.45,1.8,.8),'2f2937',(0.25,s*.12,0))
# ---------- the 40 bots, small, scared, behind ----------
n=0
for row,(y,z0) in enumerate(((13,-3.2),(18,-1.2),(23,1.0),(28,3.0))):
    for i in range(-9,10):
        x=i*4.1+(2.05 if row%2 else 0)+rng.normal(0,.25)
        if abs(x)<8.2+row*1.6: continue
        n+=1; hue=['6a3fd0','7d45e0','4f38b8','2fb6c8'][rng.integers(4)]; T=Matrix.Translation((x,y,z0+rng.normal(0,.2)))@Euler((0,0,-.03*x+rng.normal(0,.12))).to_matrix().to_4x4()
        box('bot',(0,0,7.6),(1.45,1.45,1.45),hue,par=T); box('bot',(0,0,3.6),(1.5,.9,2.4),'4a2fa0',par=T); box('bot',(-2.1,0,3.9),(.62,.8,2.2),hue,par=T); box('bot',(2.1,0,3.9),(.62,.8,2.2),hue,par=T); box('ink',(0,-1.42,7.5),(1.05,.1,.75),'0a0612',par=T)
        for s in(-1,1): box('red',(s*.55,-1.55,7.6),(.3,.06,.3),'ff2030',par=T)
print('bots',n)
MAT=dict(skin=(.5,0,0),soft=(.42,0,0),dark=(.8,0,0),tongue=(.25,0,0),gold=(.2,.9,.16),eye=(.15,0,.55),ink=(.95,0,0),glint=(.2,0,6),suit=(.28,0,0),shirt=(.5,0,.1),tie=(.3,0,.12),hood=(.62,0,0),arm=(.32,.45,0),emer=(.22,.1,.9),green=(.3,0,2.6),white=(.3,0,3),bot=(.25,.35,.10),red=(.3,0,3.2))
cube=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); fc=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def mat(n,r,m,e):
    M=bpy.data.materials.new(n); M.use_nodes=True; nt=M.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: nt.links.new(a.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=e
    if n in('ink','hood'): b.inputs['Specular IOR Level'].default_value=.08 if n=='ink' else .25
    if n in('skin','soft'): b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.6,.25,.15)
    if n in('suit','tongue','eye'): b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.12
    return M
for m,L in B.items():
    V=[];F=[];CO=[]
    for i,(M,h,col) in enumerate(L):
        for v in cube: V.append(tuple(M@Vector(v*np.array(h))))
        F+=[tuple(8*i+q for q in f) for f in fc]; CO+=[(*col,1)]*24
    me=bpy.data.meshes.new(m); me.from_pydata(V,[],F); at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); at.data.foreach_set('color',np.array(CO,np.float32).ravel()); me.update()
    o=bpy.data.objects.new(m,me); sc.collection.objects.link(o); me.materials.append(mat(m,*MAT[m]))
    bv=o.modifiers.new('b','BEVEL'); bv.width={'soft':.34,'skin':.014,'gold':.2,'tongue':.4,'suit':.35,'shirt':.12,'tie':.12,'arm':.14,'hood':.007,'bot':.12,'emer':.12}.get(m,.03); bv.segments=3 if m in('soft','gold','tongue','suit') else 2
    for p in me.polygons: p.use_smooth=m in('soft','tongue')
# diamonds
import bmesh
bm=bmesh.new()
for M,r in GEM:
    n=8; ring=lambda R,y:[bm.verts.new(M@Vector((R*math.cos(2*math.pi*(k+.5)/n),y,R*math.sin(2*math.pi*(k+.5)/n)))) for k in range(n)]
    a=ring(r,0.02); b=ring(r*.93,-r*.32); t=ring(r*.52,-r*.62)
    for A,Bq in((a,b),(b,t)): [bm.faces.new((A[k],A[(k+1)%n],Bq[(k+1)%n],Bq[k])) for k in range(n)]
    bm.faces.new(t)
me=bpy.data.meshes.new('gem'); bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); o=bpy.data.objects.new('gem',me); sc.collection.objects.link(o)
G=bpy.data.materials.new('gem'); G.use_nodes=True; b=G.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.80,.93,1,1); b.inputs['Roughness'].default_value=.04; b.inputs['Metallic'].default_value=.35; b.inputs['Emission Color'].default_value=(.45,.85,1,1); b.inputs['Emission Strength'].default_value=.5; me.materials.append(G)
# backdrop glow
me=bpy.data.meshes.new('bd'); me.from_pydata([(-90,48,-50),(90,48,-50),(90,48,70),(-90,48,70)],[],[(0,1,2,3)]); o=bpy.data.objects.new('bd',me); sc.collection.objects.link(o); M=bpy.data.materials.new('bd'); M.use_nodes=True; nt=M.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); gc=nt.nodes.new('ShaderNodeTexGradient'); gc.gradient_type='SPHERICAL'; mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); cr=nt.nodes.new('ShaderNodeValToRGB')
mp.vector_type='TEXTURE'; mp.inputs['Location'].default_value=(0,48,10); mp.inputs['Scale'].default_value=(46,46,30); cr.color_ramp.elements[0].color=(.0015,.0012,.006,1); cr.color_ramp.elements[1].color=(.10,.22,1.0,1); e=cr.color_ramp.elements.new(.45); e.color=(.05,.012,.20,1)
for a,b_ in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],gc.inputs[0]),(gc.outputs[0],cr.inputs[0]),(cr.outputs[0],em.inputs[0]),(em.outputs[0],out.inputs[0])): nt.links.new(a,b_)
em.inputs[1].default_value=1.5; me.materials.append(M)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.04,.09,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
def area(p,t,e,s,c):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-10,-22,18),(0,-3,5),10500,4,(1,.94,.86)); area((11,-22,3),(0,-3,5),1100,9,(.7,.8,1)); area((0,-20,-4),(0,-3,3),500,8,(1,.6,.5))
area((-17,9,15),(0,0,7),7500,5,(.15,.65,1)); area((18,9,13),(0,0,6),8500,5,(1,.12,.35)); area((0,12,24),(0,2,12),3500,8,(.5,.6,1)); area((0,2,26),(0,22,2),5000,26,(.55,.4,1))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; tx=3.6; co.location=(tx-.8,-40,4.2); co.rotation_euler=(Vector((tx,0,6.95))-co.location).to_track_quat('-Z','Y').to_euler(); cam.sensor_width=36; cam.lens=36/2/((35.8/2)/40)
sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=6; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.35; sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
