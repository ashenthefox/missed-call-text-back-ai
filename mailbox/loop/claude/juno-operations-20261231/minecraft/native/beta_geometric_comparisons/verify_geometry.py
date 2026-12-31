#!/usr/bin/env python3
"""Independent exact raw->voxel mesh and sampled orthographic ray depth verification."""
import pathlib,json,hashlib,itertools,collections,math
import numpy as np
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;D=P.parent/'beta_expanded_seed_sweep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=D/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json';build=P/'GEOMETRY_BUILD_RECEIPT.json';q=json.loads(parent.read_text());b=json.loads(build.read_text())
assert sha(parent)==b['parent_raw_receipt_sha256']=='1bb260a63bfff1b75a79618dda9450e357dc9759ca4547ccecb2be82db05b80d'
assert sha(P/'build_geometry.py')==b['source_sha256']
CLASS=np.zeros(256,np.uint8)
for id,v in q['native_id_material_flags'].items():
 k=int(id);CLASS[k]=1 if v.split(':')[1]=='true' else 2 if k==9 else 3 if k==10 else 0;assert CLASS[k]!=0
PRI={0:0,1:3,2:1,3:2}
DIR=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]])
MESH={};meshResults=[]
for m in b['meshes']:
 raw=[]
 for s in m['sources']:
  p=D/s['relative_raw_path'];assert sha(p)==s['sha256']
  a=np.fromfile(p,np.uint8).reshape(16,16,128);raw.append(a if m['axis']=='POS_X' else a.transpose(1,0,2))
 raw=np.concatenate(raw,axis=0);f=P/m['data_file'];assert sha(f)==m['data_sha256'];d=np.load(f);assert np.array_equal(d['raw_ids'],raw)
 cat=CLASS[raw];assert np.array_equal(cat,d['categories']) and list(cat.shape)==m['shape']
 verts,faces,cells,dirs,mats,kinds=[d[k] for k in ('vertices','quads','source_cell','direction','category','boundary_kind')]
 assert len(verts)==m['mesh_vertices'] and len(faces)==m['mesh_quads'] and len(cells)==len(dirs)==len(mats)==len(kinds)==len(faces)
 assert np.all(cells>=0) and np.all(cells<cat.shape) and np.all(dirs<6) and np.all(mats==cat[tuple(cells.T)]) and np.all(mats>0)
 actual=set((int(x),int(t),int(y),int(dr)) for (x,t,y),dr in zip(cells,dirs));assert len(actual)==len(faces)
 # independently derive exact interface set from each occupied cell's actual neighbor categories.
 expected=set();kindCounts=collections.Counter()
 for x,t,y in zip(*np.nonzero(cat)):
  v=int(cat[x,t,y]);pos=np.array([x,t,y])
  for dr,offset in enumerate(DIR):
   n=pos+offset;outside=bool(np.any(n<0) or np.any(n>=cat.shape));nv=0 if outside else int(cat[tuple(n)])
   if nv==0 or (nv!=v and PRI[v]>PRI[nv]):
    key=(int(x),int(t),int(y),dr);expected.add(key);kindCounts[1 if outside else 2 if nv==0 else 3]+=1
 assert actual==expected and dict(kindCounts)=={int(k):v for k,v in m['boundary_kinds'].items()}
 # exact grid-face corners, nonzero outward normal, unique vertices / indices.
 assert len(verts)==len(np.unique(verts,axis=0)) and np.all(faces<len(verts))
 vv=verts[faces];faceLow=vv.min(axis=1);faceHigh=vv.max(axis=1);expLow=cells.copy();expHigh=cells+1
 axis=np.argmax(np.abs(DIR[dirs]),axis=1);ix=np.arange(len(cells));isPlus=dirs%2==1
 expLow[ix[isPlus],axis[isPlus]]+=1;expHigh[ix[~isPlus],axis[~isPlus]]-=1
 assert np.array_equal(faceLow,expLow) and np.array_equal(faceHigh,expHigh)
 cross=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);assert np.all(cross==DIR[dirs])
 top=np.where(cat==1,np.arange(128)[None,None,:],-1).max(axis=2);assert int(top.max())==m['native_solid_top_max'] and int((top==127).sum())==m['native_columns_at127']
 assert int((top>=120).sum())==m['native_columns_ge120']
 first=np.argwhere(top==127);assert m['first_ceiling_axis']==(m['axis_origin']+int(first[:,0].min()) if len(first) else None)
 assert int((cat==1).sum())==m['native_solid_count'] and int((cat==2).sum())==m['native_water_count'] and int((cat==3).sum())==m['native_lava_count']
 MESH[m['name']]=(cells,dirs,mats,d);meshResults.append({'name':m['name'],'raw_native_bytes_verified':raw.size,'mesh_faces_verified':len(expected),'mesh_vertices_verified':len(verts),'face_kind_counts':dict(kindCounts),'exact_native_face_mapping':True})
rng=np.random.default_rng(987654321);rasterResults=[]
palette=np.rint(np.array([[0,0,0],[214,186,139],[42,158,210],[242,103,51]])[:,None,:]*np.array([.70,.91,.85,.66,.58,1.0])[None,:,None]).astype(np.uint8)
for r in b['rasters']:
 f=P/r['pixelmap_file'];im=P/r['raster_file'];assert sha(f)==r['pixelmap_sha256'] and sha(im)==r['raster_sha256']
 d=np.load(f);rgba=np.array(Image.open(im).convert('RGBA'));ids=d['face_id'];depth=d['depth'];cells,dirs,mats,mesh=MESH[r['mesh']]
 right,up,view,center,scale,width,height=d['right'],d['up'],d['view'],d['center'],float(d['scale']),*map(int,d['size'])
 assert ids.shape==(height,width)==depth.shape and rgba.shape==(height,width,4)
 assert np.array_equal(d['palette'],palette)
 assert np.allclose(np.stack((right,up,view))@np.stack((right,up,view)).T,np.eye(3),atol=1e-9)
 vis=ids>=0;assert np.all(ids[vis]<len(cells)) and int(vis.sum())==r['visible_face_pixels']
 assert np.array_equal(rgba[:,:,3],vis.astype(np.uint8)*255)
 assert np.array_equal(rgba[vis,:3],palette[mats[ids[vis]],dirs[ids[vis]]]) and np.all(rgba[~vis,:3]==0)
 assert np.all(np.isfinite(depth[vis])) and np.all(np.isneginf(depth[~vis]))
 # Independent analytic orthographic ray against all exact unit voxel faces; closest face depth at each sampled pixel.
 axis=np.argmax(np.abs(DIR[dirs]),axis=1);facePlane=cells[np.arange(len(cells)),axis]+(dirs%2)
 front=(DIR[dirs]@view)>0;free=np.arange(3)[None,:]!=axis[:,None]
 visibleCoords=np.argwhere(vis);emptyCoords=np.argwhere(~vis)
 sel=np.concatenate([visibleCoords[rng.choice(len(visibleCoords),min(96,len(visibleCoords)),replace=False)],emptyCoords[rng.choice(len(emptyCoords),min(32,len(emptyCoords)),replace=False)]])
 for iy,ix in sel:
  u=(ix+.5-width/2)/scale+center[0];v=center[1]-(iy+.5-height/2)/scale
  base=right*u+up*v
  t=(facePlane-base[axis])/view[axis]
  hit=base[None,:]+t[:,None]*view[None,:]
  inside=front&np.all((~free)|((hit>=cells-1e-8)&(hit<=cells+1+1e-8)),axis=1)
  chosen=ids[iy,ix]
  if not inside.any():assert chosen==-1
  else:
   best=t[inside].max();assert chosen>=0 and inside[chosen] and abs(t[chosen]-best)<2e-5 and abs(float(depth[iy,ix])-best)<2e-4,(r['tag'],int(ix),int(iy),chosen,best)
 rasterResults.append({'tag':r['tag'],'pixels_color_and_face_id_verified':int(vis.sum()),'native_geometry_depth_ray_sample_pixels':len(sel),'all_depth_samples_verified':True})
# Full-resolution final composition contains exact underlying visible raster pixels except deliberate annotation marks.
placements={'onset_1920x1080.png':[('onset_x',164,297),('onset_z',1074,297)],'distant_1920x1080.png':[('far_tall',92,298),('far_no_tall',1002,298),('far_tall_zoom',511,366),('far_no_tall_zoom',1421,366)]}
composition=[]
for name,places in placements.items():
 canvas=np.array(Image.open(P/name).convert('RGB'));assert canvas.shape==(1080,1920,3)
 for tag,x,y in places:
  a=np.array(Image.open(P/f'{tag}_raster.png').convert('RGBA'));v=a[:,:,3]>0
  actual=canvas[y:y+a.shape[0],x:x+a.shape[1]]
  matching=int(np.all(actual[v]==a[v,:3],axis=1).sum());total=int(v.sum())
  # only onset marker overlay can intentionally replace a small set of exact geometry pixels.
  assert (matching==total if not tag.startswith('onset') else matching/total>.999)
  composition.append({'image':name,'raster':tag,'native_visible_geometry_pixels':total,'pixels_preserved_in_final_composition':matching})
for v in b['visuals']:
 f=P/v['file'];assert sha(f)==v['sha256'] and list(Image.open(f).size)==v['size']
 assert v['size'] in ([1920,1080],[320,180])
out={'scope':'Independent raw native ID array verification, exact unit voxel-face topology, orthographic nearest-face ray audit and final PNG visible pixel mapping. Original false-color diagnostic graphics only, no Minecraft render or interpolated distant terrain. Mobile graphics are dedicated small composition/resampling.','parent_native_raw_receipt_sha256':sha(parent),'build_receipt_sha256':sha(build),'verifier_sha256':sha(P/'verify_geometry.py'),'meshes':meshResults,'raster_checks':rasterResults,'composition_checks':composition,'output_visuals':b['visuals'],'native_raw_voxels_verified':sum(x['raw_native_bytes_verified'] for x in meshResults),'exact_mesh_faces_verified':sum(x['mesh_faces_verified'] for x in meshResults),'raster_visible_pixels_verified':sum(x['pixels_color_and_face_id_verified'] for x in rasterResults),'independent_ray_pixels_verified':sum(x['native_geometry_depth_ray_sample_pixels'] for x in rasterResults),'actual_client_or_gameplay':False}
(P/'GEOMETRY_INDEPENDENT_VERIFICATION_RECEIPT.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k.endswith('verified')})
