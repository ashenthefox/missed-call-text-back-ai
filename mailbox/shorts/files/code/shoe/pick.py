import sys, numpy as np; sys.path.insert(0,"/home/claude/shoe"); from world import *
D="/home/claude/shoe/dl/"
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def recolor(im, kind):
    n_=len(im.pixels); p=np.empty(n_,np.float32); im.pixels.foreach_get(p); p=p.reshape(-1,4); c=p[:,:3]; mx,mn=c.max(1),c.min(1); lum=c@np.array([.3,.59,.11],np.float32); sat=(mx-mn)/np.maximum(mx,1e-3); r,g,b=c.T
    if kind=="grey": coat=ss(.45-sat,0,.12)*ss(.80-lum,0,.20)*ss(lum,.10,.18)*(1-ss(r-b,.06,.14))
    else: coat=ss(sat,.42,.58)*ss(r-b,.18,.32)*ss(lum,.05,.12)
    k=(.075+.12*lum)[:,None]; new=np.array([.80,.86,1.12],np.float32)*k; p[:,:3]=c*(1-coat[:,None])+new*coat[:,None]; im.pixels.foreach_set(p.ravel()); im.update()
s=setup(1800,1080,24,exposure=.25); night_world(k=1.0); ground()
for i,(n,k) in enumerate((("cartoon-wolf","grey"),("cartoon-fox","or"),("fox-cub","or"),("fox-mascot-character","or"),("anthro-wolf-character","grey"))):
    old=set(bpy.data.objects); oi=set(bpy.data.images); bpy.ops.import_scene.gltf(filepath=D+n+".glb"); new=[o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type=="MESH":
            for m in o.data.materials:
                b=[q for q in m.node_tree.nodes if q.type=="BSDF_PRINCIPLED"][0]; t=b.inputs["Base Color"].links[0].from_node
                while t.type!="TEX_IMAGE": t=[l.from_node for j in t.inputs for l in j.links][0]
                recolor(t.image,k); b.inputs["Sheen Weight"].default_value=.5; b.inputs["Roughness"].default_value=.7
            z=min((o.matrix_world@v.co).z for v in o.data.vertices); H=max((o.matrix_world@v.co).z for v in o.data.vertices)-z; root=[q for q in new if q.parent is None][0]; sc=1.5/H; root.scale=tuple(x*sc for x in root.scale); root.location=(-2.5+1.25*i,0,-z*sc)
            print(n,"H",round(H,2))
light("AREA",(-2.5,-4.5,3.4),420,(1.,.88,.72),2.,(0,0,.8)); light("AREA",(3.6,3.0,3.4),620,(.36,.50,1.),2,(0,0,.8)); light("AREA",(-3.8,2.6,3.0),360,(.8,.3,1.),2,(0,0,.8)); light("AREA",(2.8,-4,1.4),150,(.8,.85,1.),2.,(0,0,.8))
s.camera=camera((0,-7.6,1.15),(0,0,.76),44); s.render.filepath="/home/claude/shoe/pick.jpg"; bpy.ops.render.render(write_still=True)
