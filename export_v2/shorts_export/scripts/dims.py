import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zshorts as z, bpy
ids = ["modular_factory_facade","modular_urban_apartments_facade","modular_chainlink_fence","concrete_road_barrier","covered_car","street_lamp_01","fire_hydrant","metal_trash_can","Barrel_01","utility_box_01","old_tyre","modular_street_seating","modular_fire_escape"]
z.reset(64,64,samples=1)
for i in ids:
    try:
        before=set(bpy.data.objects); p=z.ph_model(i); r=z.prop(p)
        bpy.context.view_layer.update()
        lo,hi=z._world_bounds([o for o in bpy.data.objects if o not in before]) 
        print("DIM",i,[round(x,2) for x in (hi-lo)],"min",[round(x,2) for x in lo])
    except Exception as e: print("ERR",i,e)
