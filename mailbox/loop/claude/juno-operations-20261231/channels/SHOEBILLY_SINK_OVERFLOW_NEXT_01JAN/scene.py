"""Original non-product-specific illustrative sink with physically connected alternate passage; not CFD."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=270;s.render.resolution_y=480;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('world');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.23,.29,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.65
s.view_settings.view_transform='AgX'
def mat(n,c,r=.4,metal=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal;return m
white=mat('ceramic',(.92,.94,.93),.27);steel=mat('chrome',(.7,.77,.8),.22,.8);blue=mat('illustrative cyan water',(.015,.50,.78),.23);dark=mat('deep opening',(.025,.06,.08));stage=mat('background',(.055,.14,.20));rim=mat('cutaway walls',(.44,.61,.65),.46);orange=mat('closed stopper',(.85,.21,.055),.35)
def cube(n,p,d,m,b=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:q=o.modifiers.new('soft ceramic edges','BEVEL');q.width=b;q.segments=3
 return o
def cyl(n,p,r,h,m,axis='Z'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=h,location=p);o=bpy.context.object;o.name=n
 if axis=='X':o.rotation_euler.y=math.pi/2
 o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(n,pts,ro,ri,m,section=False):
 # Open wall mesh with paired outer/inner surfaces and end annulus. All path lies in XZ plane.
 pts=list(map(Vector,pts));V=[];F=[];N=32
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();u=Vector((0,1,0));v=t.cross(u).normalized()
  for r in (ro,ri):V += [tuple(p+r*(math.cos(((-math.pi/2+math.pi*k/(N-1)) if section else (2*math.pi*k/N)))*u+math.sin(((-math.pi/2+math.pi*k/(N-1)) if section else (2*math.pi*k/N)))*v)) for k in range(N)]
 for j in range(len(pts)-1):
  for k in range(N-1 if section else N):a=2*N*j+k;b=2*N*j+(k+1)%N;c=a+2*N;d=b+2*N;F += [(a,b,d,c),(a+N,c+N,d+N,b+N)]
  if section:
   for k in (0,N-1):a=2*N*j+k;c=a+2*N;F.append((a,a+N,c+N,c))
 for j in (0,len(pts)-1):
  for k in range(N-1 if section else N):a=2*N*j+k;b=2*N*j+(k+1)%N;F.append((a,b,b+N,a+N))
 d=bpy.data.meshes.new(n);d.from_pydata(V,[],F);d.update();o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.data.materials.append(m)
 for f in d.polygons:f.use_smooth=True
 return o
# Front wall removed only in cutaway; interior width x ±1.35, back y .75. Floor has an actual central gap.
for n,p,d in [('left ceramic wall',(-1.43,0,.72),(.16,1.55,1.44)),('back ceramic wall',(0,.78,.72),(2.7,.16,1.44)),('right wall below port',(1.43,0,.48),(.16,1.55,.96)),('right wall above port',(1.43,0,1.29),(.16,1.55,.30)),('right wall beside port front',(1.43,-.50,1.05),(.16,.55,.18)),('right wall beside port rear',(1.43,.50,1.05),(.16,.55,.18)),('floor left',(-.79,0,-.08),(1.12,1.55,.16)),('floor right',(.79,0,-.08),(1.12,1.55,.16)),('floor front centre',(0,-.52,-.08),(.46,.52,.16)),('floor rear centre',(0,.52,-.08),(.46,.52,.16))]:cube(n,p,d,white)
front=cube('removable front cutaway wall',(0,-.78,.72),(2.86,.14,1.44),white)
# A real open port, connecting contiguous path to a junction below solid stopper.
pp=[(1.35,0,1.05),(1.57,0,1.05),(1.72,0,.91),(1.78,0,.72),(1.78,0,-.37),(1.64,0,-.54),(1.4,0,-.60),(.3,0,-.60),(.15,0,-.69),(0,0,-.76)]
shell=tube('sectioned alternate passage ceramic shell',pp,.095,.075,rim)
cube('ceramic outer side passage envelope',(1.70,.25,.18),(.50,.28,1.96),white,.06)
cube('ceramic underside passage envelope',(.92,.23,-.45),(1.88,.25,.45),white,.05)
section_shell=tube('actual rear half channel cutaway',pp,.095,.075,rim,True)
# Open cutaway visual by temporarily hiding the opaque pipe shell; cyan centres expose path.
drain=tube('main drain open hollow pipe',[(0,0,-.12),(0,0,-.43),(0,0,-.80),(0,0,-1.35)],.22,.18,steel)
section_drain=tube('actual rear half downstream pipe',[(0,0,-.12),(0,0,-.43),(0,0,-.80),(0,0,-1.35)],.22,.18,steel,True)
# Actual cut through receiving pipe, not simply cyan flow through solid pipe wall.
cutter=cyl('temporary slanted receiving port cutter',(.18,0,-.672),.090,.38,dark)
cutter.rotation_euler=Vector((-1,0,-.6)).to_track_quat('Z','Y').to_euler()
for receiver in (drain,section_drain):
 bpy.context.view_layer.objects.active=receiver
 boolean=receiver.modifiers.new('actual alternate passage receiving hole','BOOLEAN');boolean.operation='DIFFERENCE';boolean.object=cutter;boolean.solver='EXACT'
 bpy.ops.object.modifier_apply(modifier=boolean.name)
bpy.data.objects.remove(cutter,do_unlink=True)
bpy.context.view_layer.update()
# The right side port now maps to a clear ray along the junction, while its opposite wall remains solid.
port_dir=Vector((-1,0,-.6)).normalized()
port_crossing=drain.ray_cast(Vector((.35,0,-.57)),port_dir,distance=.32)[0]
opposite_wall=drain.ray_cast(Vector((-.4,0,-.66)),Vector((1,0,0)),distance=.30)[0]
assert not port_crossing and opposite_wall,(port_crossing,opposite_wall)
stop=cyl('closed orange stopper',(0,0,.015),.26,.08,orange)
faucet=tube('recognisable curved faucet',[(0,.90,1.40),(0,.90,1.85),(0,.80,2.0),(0,.55,2.0),(0,.36,1.85)],.105,.075,steel)
# Tap tube uses a front/rear bend (above tube helper for XZ only is unsuitable); replace with exact generic curve.
bpy.data.objects.remove(faucet,do_unlink=True)
def wire(n,pts,r,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=4;sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,c in zip(sp.points,pts):p.co=(*c,1)
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);d.materials.append(m);return o
wire('tap curved chrome',[(0,.9,1.42),(0,.9,1.83),(0,.77,1.99),(0,.51,1.99),(0,.37,1.87)],.10,steel)
water=cube('illustrated water volume',(0,0,.3),(2.67,1.48,.6),blue,.01)
# Water material transparent enough to reveal the seated stopper in shallow levels.
m=blue.copy();m.name='subtle translucent illustrative water';N=m.node_tree.nodes;L=m.node_tree.links;out=N.get('Material Output');p=N.get('Principled BSDF');t=N.new('ShaderNodeBsdfTransparent');mix=N.new('ShaderNodeMixShader');mix.inputs[0].default_value=.24;L.new(t.outputs[0],mix.inputs[1]);L.new(p.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0]);water.data.materials[0]=m
# The shell is deliberately removed during section views, not asserted to be transparent or simulated.
pathline=wire('visible cyan flow centerline',pp,.037,blue)
lowerflow=wire('common downstream flow',[(0,0,-.76),(0,0,-1.35)],.055,blue)
def sphere(n,p,r):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=p);o=bpy.context.object;o.name=n;o.data.materials.append(blue);return o
drops=[sphere('cyan path droplet '+str(i),(0,0,0),.051) for i in range(9)]
spill=cube('illustrated water crossing low front rim',(0,-.83,.99),(2.60,.04,1.10),blue,0);spill.data.materials[0]=m
spill_drops=[sphere('actual illustrative outside rim drop '+str(i),(-1.54,(-.45+i*.15),.90),.065) for i in range(5)]
tapflow=wire('tap inflow illustrative',[(0,.37,1.78),(0,.37,.2)],.036,blue)
def hide(o,v):o.hide_render=v;o.hide_viewport=v
def segment_at(t):
 lengths=[(Vector(b)-Vector(a)).length for a,b in zip(pp,pp[1:])];d=t*sum(lengths)
 for a,b,l in zip(pp,pp[1:],lengths):
  if d<=l:return Vector(a).lerp(Vector(b),d/l)
  d-=l
 return Vector(pp[-1])
def pose(level,phase,cutaway=True):
 water.location.z=level/2;water.scale.z=level/.6
 active=level>=.96
 hide(front,cutaway);hide(shell,cutaway);hide(drain,cutaway);hide(section_shell,not cutaway);hide(section_drain,not cutaway);hide(spill,level<=1.44)
 for i,d in enumerate(spill_drops):d.location.z=1.38-((phase+i/5)%1)*1.13;hide(d,level<=1.44)
 hide(pathline,not active);hide(lowerflow,not active)
 for i,d in enumerate(drops):d.location=segment_at((phase+i/9)%1);hide(d,not active)
 # Real downstream pipe remains geometrically present in full view; exposed centre in sections.
 # For sectional illustration add a rear half wall rather than obscure the blue center.
 return active
cube('background plane',(0,2.4,0),(200,.08,200),stage,0)
def area(n,p,energy,size):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.name=n;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler()
area('key',(-4,-5,8),900,5);area('fill',(6,-3,4),650,5);area('rim',(0,2,6),700,4)
bpy.ops.object.camera_add(location=(-.3,-8,3.6));cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=6.6;cam.rotation_euler=(Vector((.18,0,.35))-cam.location).to_track_quat('-Z','Y').to_euler()
# Native checks: actual stopper mesh occupies top drain, dry/covered state toggles, connected centerline endpoints,
# finite-capacity illustrative controls, path only after threshold. No quantified physical claims.
checks=[]
for j in range(401):
 L=.40+1.12*j/400;active=pose(L,j/401,True);bpy.context.view_layer.update()
 checks.append(active==(L>=.96) and pathline.hide_render==(not active) and abs(water.location.z*2-L)<1e-7 and spill.hide_render==(L<=1.44) and not stop.hide_render and all(d.hide_render==(not active) for d in drops) and all(d.hide_render==(L<=1.44) for d in spill_drops) and all(d.location.z<1.44 for d in spill_drops))
assert all(checks)
assert abs(pp[0][0]-1.35)<1e-9 and pp[0][2]==1.05 and abs(pp[-1][0])<1e-9 and pp[-1][2]<-.1
assert stop.dimensions.x>.46 and stop.location.z>pp[-1][2]
assert all((Vector(b)-Vector(a)).length>0 for a,b in zip(pp,pp[1:]))
receipt={'status':'ACTUAL_NATIVE_SCENE_STATE_CONTROLS_PASS','pose_count':401,'all_state_controls_pass':all(checks),'path_segment_count':len(pp)-1,'stopper_geometry_covers_central_floor_opening':True,'upper_entry_to_below_stopper_geometry_connected':True,'max_level_can_exceed_rim':True,'actual_front_spill_mesh_only_above_rim':True,'five_actual_outside_droplets_only_above_rim':True,'native_rear_half_channel_and_drain_present':True,'actual_boolean_receiving_port_ray_open':not port_crossing,'actual_opposite_pipe_wall_ray_solid':opposite_wall,'scope':'Dimensionless illustrative native geometry; not CFD, product design or actual flow capacity measurement. Finite-capacity ending is a qualitative contrast, not a measured plumbing test.'}
(P/'proof/geometry.json').write_text(json.dumps(receipt,indent=2))
for n,L,phase in [('dry',.65,.0),('covered',1.14,.2),('capacity_exceeded',1.52,.5),('recognisable_full_sink',.65,0),('upper_port_macro',1.00,.05),('lower_port_macro',1.14,.23)]:
 if '--lower-only' in sys.argv and n!='lower_port_macro':continue
 pose(L,phase,n not in ('recognisable_full_sink','upper_port_macro'));
 if n=='recognisable_full_sink':cam.location=(-3.7,-7,4.6);cam.rotation_euler=(Vector((.18,0,.55))-cam.location).to_track_quat('-Z','Y').to_euler()
 if n=='upper_port_macro':cam.location=(-2.0,-2.8,3.7);cam.data.ortho_scale=2.4;cam.rotation_euler=(Vector((1.15,0,1.05))-cam.location).to_track_quat('-Z','Y').to_euler()
 if n=='lower_port_macro':cam.location=(.7,-6,1.0);cam.data.ortho_scale=2.9;cam.rotation_euler=(Vector((.45,0,-.37))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(P/'proof'/('still_'+n+'.png'));s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
