#!/usr/bin/env python3
import csv,json,pathlib,hashlib,zipfile
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ys=[-64,-2,-1,0,1,2,126,127,128,129,256]
cols={8:('BOTTOM_GLOW',89,0),24:('TOP_GLOW_BOTTOM_STONE',1,89),40:('OPEN_SHAFT',0,0)}
height={42:{8:74,24:128,40:83},1337:{8:64,24:128,40:67}}
rows=[];rays=[];guards=[];norm=[]
for seed in (42,1337):
 log=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['NATIVE_VERTICAL_QUERY_PROBE_PASS',str(seed)] in log
 rr=[r for r in log if r and r[0]=='VOID_ROW'];assert len(rr)==33
 for r in rr:
  _,ss,name,x,y,id,meta,air,material,valid,sky,combined,rawSky,rawBlock,h=r
  x,y,id,meta,combined,rawSky,rawBlock,h=map(int,(x,y,id,meta,combined,rawSky,rawBlock,h))
  nameEx,bot,top=cols[x];assert ss==str(seed) and name==nameEx and y in ys and h==height[seed][x]
  assert id==(bot if y==0 else top if y==127 else 0) and meta==0
  assert air==material==str(id==0).lower() and valid==str(0<=y<128).lower() and sky==str(y>=h).lower()
  if x==8:
   expected= (0,0,15) if y<0 else (15,0,15) if y==0 else (14,0,14) if y==1 else (13,0,13) if y==2 else (15,15,0)
  elif x==24:
   expected=(0,0,0) if y<=2 else (14,14,14) if y==126 else (15,0,15)
  else:expected=(0,0,0) if y<=2 else (15,15,0)
  assert (combined,rawSky,rawBlock)==expected
  rows.append({'seed':seed,'column':name,'x':x,'y':y,'z':8,'native_block_id':id,'native_metadata':meta,'native_air_id':air=='true','native_air_material':material=='true','native_in_range_loaded_coordinate':valid=='true','native_sky_visibility':sky=='true','native_combined_light':combined,'native_raw_sky_light':rawSky,'native_raw_block_light':rawBlock,'native_heightmap_value':h})
 assert {(int(r[3]),int(r[4])) for r in rr}=={(x,y) for x in cols for y in ys}
 rg=[r for r in log if r and r[0]=='VOID_WRITE_GUARD'];assert len(rg)==3
 for r in rg:
  _,ss,x,b,a,bot,top=r;x,bot,top=map(int,(x,bot,top));assert ss==str(seed) and b==a=='false' and (bot,top)==cols[x][1:]
  guards.append({'seed':seed,'x':x,'native_below_write_returned':False,'native_above_write_returned':False,'native_bottom_id_retained':bot,'native_top_id_retained':top})
 ra=[r for r in log if r and r[0]=='VOID_RAY'];assert len(ra)==15
 for r in ra:
  _,ss,tag,x,y0,y1,status,hx,hy,hz,face,hitY,id=r
  x=int(x);assert ss==str(seed);bot,top=cols[x][1:];expected=None
  if tag=='down_cross_bottom':assert (float(y0),float(y1))==(2.75,-2.75);expected=(x,0,8,1,1.0,bot) if bot else None
  elif tag=='up_cross_bottom':assert (float(y0),float(y1))==(-2.75,2.75);expected=(x,0,8,0,0.0,bot) if bot else None
  elif tag=='down_cross_top':assert (float(y0),float(y1))==(130.75,125.75);expected=(x,127,8,1,128.0,top) if top else None
  elif tag=='below_only':assert (float(y0),float(y1))==(-.25,-2.75)
  elif tag=='above_only':assert (float(y0),float(y1))==(128.25,131.75)
  else:raise AssertionError(tag)
  if expected is None:assert status=='NULL' and [hx,hy,hz,face,hitY,id]==['-']*6
  else:assert status=='HIT' and (int(hx),int(hy),int(hz),int(face),float(hitY),int(id))==expected
  rays.append({'seed':seed,'x':x,'z':8,'test':tag,'from_y':float(y0),'to_y':float(y1),'native_hit':list(expected) if expected else None})
 norm.append(([r[2:-1] for r in rr],[r[2:] for r in rg],[r[2:] for r in ra]))
assert norm[0]==norm[1]
jar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('fd.class','lm.class','eb.class','vf.class','bt.class','uu.class')}
summary={'seeds':2,'native_block_and_light_query_rows':66,'native_ray_queries':30,'native_ray_hits_only_in_range_blocks':10,'native_wholly_outside_ray_nulls':12,'native_outside_write_attempts_rejected':12,'native_raw_light_clamp_below_positive_with_in_range_glowstone':True,'native_combined_light_below_remains_zero':True,'native_raw_light_clamp_above_positive_with_in_range_glowstone':True,'native_raw_light_control_stone_and_open_below_zero':True,'same_non_heightmap_trace_across_seeds':True,'native_heightmap_seed_variation_retained':True}
q={'scope':'Exact stock Beta1.7.3 native vertically bounded block lookup, raw light channel lookup, combined light lookup, sky visibility, write guard, and finite stock block ray query in disposable ordinary in-memory world. Native staged boundary blocks, actual native light updates no raw array override, no player/entities/client/render/traversal/damage tests. Raw light is boundary-clamped accessor, not a physical light measurement below/above world.','source_semantics':['fd.a/e block/meta in valid horizontal and vertical 0<=y<128, returns0 outside. fd.i false outside Y; fd.d and fd.f air ID/material derive block accessor.','fd.n combined light returns0 below, clamps above to127 in normal horizontal in-range path. fd.a(eb,... ) raw light clamps y<0 to0 and y>=128 to127 before lookup; direct raw channel is not spatial evidence beyond domain.','fd.o sky visibility false below and true above for horizontally valid columns, ordinary in-range heightmap below.','Native stock block ray uses fd.a/e at visited grid coordinates and block collision ray routines; wholly outside vertical range short tested rays null, crossing tested rays only hit actual y0 or y127 staged solids. No universal ray/traversal claim.','Out-of-range writes via tested fd.b(x,y,z,id,meta) return false and preserve in-range blocks.'],'summary':summary,'official_client_jar_sha256':sha(jar),'source_class_hashes':classes,'source_sha256':sha(P/'NativeVerticalQueryProbe.java'),'verifier_sha256':sha(P/'verify_vertical.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'rows':rows,'ray_queries':rays,'write_guards':guards,'actual_gameplay_verified':False}
(P/'NATIVE_VERTICAL_QUERY_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
