"""Minimal headless bpy smoke test: import a glb, light it, render one frame.
Usage: python test_render.py <glb> <out.png> [engine] [samples]
"""
import sys, time, math
import bpy

glb, out = sys.argv[1], sys.argv[2]
engine = sys.argv[3] if len(sys.argv) > 3 else "CYCLES"
samples = int(sys.argv[4]) if len(sys.argv) > 4 else 24

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# --- import asset
bpy.ops.import_scene.gltf(filepath=glb)
actions = [a.name for a in bpy.data.actions]
print("ACTIONS:", actions)
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if arm and actions:
    pick = next((a for a in actions if "Run" in a), actions[0])
    arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions[pick]
    print("USING ACTION:", pick)

# --- ground
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = bpy.context.object
mat = bpy.data.materials.new("ground")
mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.35, 0.37, 0.4, 1)
ground.data.materials.append(mat)

# --- sky + sun
world = bpy.data.worlds.new("w")
scn.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.7, 0.95, 1)
bg.inputs["Strength"].default_value = 1.0
bpy.ops.object.light_add(type="SUN", location=(5, -5, 8))
sun = bpy.context.object
sun.data.energy = 4
sun.rotation_euler = (math.radians(50), 0, math.radians(35))

# --- camera
bpy.ops.object.camera_add(location=(5.5, -7.5, 2.2))
cam = bpy.context.object
cam.rotation_euler = (math.radians(80), 0, math.radians(36))
scn.camera = cam

# --- render settings (vertical 9:16)
scn.render.resolution_x, scn.render.resolution_y = 540, 960
scn.render.resolution_percentage = 100
scn.frame_set(14)
scn.render.engine = engine
if engine == "CYCLES":
    scn.cycles.device = "CPU"
    scn.cycles.samples = samples
    scn.cycles.use_denoising = True
    scn.render.threads_mode = "FIXED"
    scn.render.threads = 2
scn.render.filepath = out
scn.render.image_settings.file_format = "PNG"

t = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDER_OK engine={engine} samples={samples} seconds={time.time()-t:.1f}")
