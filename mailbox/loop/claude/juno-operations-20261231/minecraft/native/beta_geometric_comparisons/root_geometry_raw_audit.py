from pathlib import Path
import json,hashlib
import numpy as np
p=Path(__file__).resolve().parent;n=p.parent/'beta_expanded_seed_sweep'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'GEOMETRY_BUILD_RECEIPT.json';d=json.loads(s.read_text());v=p/'GEOMETRY_INDEPENDENT_VERIFICATION_RECEIPT.json';a=json.loads(v.read_text());assert a['build_receipt_sha256']==sha(s)
assert d['parent_raw_receipt_sha256']==sha(n/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json')
ct=np.zeros(256,np.uint8);ct[[1,2,3,7,12,13,24,79]]=1;ct[9]=2;ct[10]=3
dirs=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]])
rawcount=0;faces=0
for x in d['meshes']:
 arrs=[]
 for src in x['sources']:
  f=n/src['relative_raw_path'];assert sha(f)==src['sha256'];q=np.frombuffer(f.read_bytes(),dtype=np.uint8).reshape(16,16,128)
  arrs.append(q if x['axis']=='POS_X'else q.transpose(1,0,2))
 raw=np.concatenate(arrs,axis=0);z=p/x['data_file'];assert sha(z)==x['data_sha256'];m=np.load(z,allow_pickle=False)
 assert raw.shape==tuple(x['shape']) and np.array_equal(raw,m['raw_ids']);rawcount+=raw.size
 cats=ct[raw];assert np.array_equal(cats,m['categories'])
 top=np.where(cats==1,np.arange(128),-1).max(axis=2);assert int((top==127).sum())==x['native_columns_at127'] and int(top.max())==x['native_solid_top_max']
 cells=m['source_cell'].astype(int);ds=m['direction'];quad=m['vertices'][m['quads']]
 axis=ds//2;plane=cells[np.arange(len(cells)),axis]+(ds%2)
 for b in range(4):
  assert np.array_equal(quad[np.arange(len(cells)),b,axis],plane)
 assert np.all(np.max(quad-cells[:,None,:],axis=(1,2))<=1) and np.all(np.min(quad-cells[:,None,:],axis=(1,2))>=0)
 assert np.array_equal(cats[tuple(cells.T)],m['category'])
 keys=np.column_stack([cells,ds]);assert len(np.unique(keys,axis=0))==len(keys)==x['mesh_quads'];faces+=len(keys)
 # Derive total expected boundaries via adjacent axis slices, including crop edges and priority interfaces.
 priority=np.array([0,3,1,2]);expected=0
 for ax in range(3):
  aa=np.take(cats,range(cats.shape[ax]-1),axis=ax);bb=np.take(cats,range(1,cats.shape[ax]),axis=ax)
  expected+=np.count_nonzero((aa!=bb)&((aa>0)|(bb>0)))
  expected+=np.count_nonzero(np.take(cats,0,axis=ax))+np.count_nonzero(np.take(cats,cats.shape[ax]-1,axis=ax))
 assert expected==len(keys)
 for j in range(6):
  c=cells[ds==j];assert np.all(c>=0)
assert rawcount==524288 and faces==116661
out={'build_source_sha256':sha(s),'independent_native_geometry_receipt_sha256':sha(v),'exact_raw_voxels_checked':rawcount,'exact_unit_face_count_checked':faces,'scope':'Independent source bytes/canonical axis/voxel category/quad plane and interface-count check. Existing separate independent raster-depth check authoritative. Not a rendered game/client.'}
(p/'ROOT_GEOMETRY_RAW_AUDIT.json').write_text(json.dumps(out,indent=2));print(out)
