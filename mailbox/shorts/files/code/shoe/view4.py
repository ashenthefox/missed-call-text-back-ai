import sys; sys.path.insert(0,"/home/claude/shoe"); from world import *
s=setup(1500,560,10,exposure=.4); night_world(top=(.4,.4,.45),mid=(.4,.4,.45),low=(.4,.4,.45),stars=False)
bpy.ops.import_scene.gltf(filepath="/home/claude/shoe/dl/cartoon-fox.glb"); o=[q for q in bpy.data.objects if q.type=="MESH"][0]; M=o.matrix_world.copy(); me=o.data
for i,a in enumerate((0,45,90,180)): c=bpy.data.objects.new("c",me); link(c); c.matrix_world=Matrix.Translation((-2.7+1.8*i,0,0))@Matrix.Rotation(D2R(a),4,"Z")@M
bpy.data.objects.remove(o); light("AREA",(-2.5,-4,3.2),400,(1,1,1),2,(0,0,1)); s.camera=camera((0,-8,1.0),(0,0,.95),38); s.render.filepath="/home/claude/shoe/view.jpg"; bpy.ops.render.render(write_still=True)
