import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *
s=setup(1960,1000,16,exposure=.25); night_world(k=1.); old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath="/home/claude/shoe/dl/cartoon-fox.glb"); o=[q for q in bpy.data.objects if q.type=="MESH" and q not in old][0]; M=o.matrix_world.copy(); me0=o.data
m0=me0.materials[0]; t=[q for q in m0.node_tree.nodes if q.type=="BSDF_PRINCIPLED"][0].inputs["Base Color"].links[0].from_node
while t.type!="TEX_IMAGE": t=[l.from_node for j in t.inputs for l in j.links][0]
TN=t.name
for i,k in enumerate(("open","left","shock","smug","blink","open","open")):
    me=me0.copy(); m=me0.materials[0].copy(); me.materials[0]=m; b=[q for q in m.node_tree.nodes if q.type=="BSDF_PRINCIPLED"][0]; t=m.node_tree.nodes[TN]
    t.image=bpy.data.images.load(f"/home/claude/shoe/gen4/ashen_{k}.png"); b.inputs["Roughness"].default_value=.75; b.inputs["Sheen Weight"].default_value=.35; b.inputs["Emission Strength"].default_value=0
    c=bpy.data.objects.new("c",me); link(c); a=(0,0,0,0,0,75,180)[i]; row=i//4; c.matrix_world=Matrix.Translation((-2.75+1.85*(i%4),0,2.05*(1-row)))@Matrix.Rotation(D2R(a),4,"Z")@M
bpy.data.objects.remove(o); light("AREA",(-2.5,-5.5,4.4),620,(1.,.9,.78),2.2,(0,0,1.9)); light("AREA",(4.6,3.0,4.4),700,(.36,.50,1.),2,(0,0,1.9)); light("AREA",(-4.8,2.6,4.0),420,(.8,.3,1.),2,(0,0,1.9)); light("AREA",(2.8,-5,1.4),160,(.8,.85,1.),2.,(0,0,1.8))
s.camera=camera((0,-10.6,2.1),(0,0,1.98),42); s.render.filepath="/home/claude/shoe/view5.jpg"; bpy.ops.render.render(write_still=True)
