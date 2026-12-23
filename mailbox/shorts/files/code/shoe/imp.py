import bpy, sys, numpy as np, os
D="/home/claude/shoe/dl/"
for s in ("anthro-fox-character","anthro-wolf-character","fox-mascot-character","cartoon-fox"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=D+s+".glb"); obs=[o for o in bpy.data.objects if o.type=="MESH"]; o=obs[0]; bpy.context.view_layer.update(); me=o.data; M=np.array(o.matrix_world)
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); f=np.array([t.vertices[:] for t in me.loop_triangles]); lt=np.array([t.loops[:] for t in me.loop_triangles]); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2)
    mt=me.materials[0]; bs=[n for n in mt.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0]; ln=bs.inputs["Base Color"].links; nd=ln[0].from_node
    while nd.type!="TEX_IMAGE": nd=[l.from_node for i in nd.inputs for l in i.links][0]
    im=nd.image; w,h=im.size; px=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[...,:3]
    np.savez_compressed(D+s+".npz",v=v,f=f,uv=uv[lt],tex=(np.clip(px,0,1)*255).astype(np.uint8)); print(s,len(v),len(f),(w,h),"min",v.min(0).round(3),"max",v.max(0).round(3), "parts",len(obs))
