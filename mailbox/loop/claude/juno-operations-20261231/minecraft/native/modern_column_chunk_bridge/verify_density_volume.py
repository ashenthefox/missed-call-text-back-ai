#!/usr/bin/env python3
from pathlib import Path
import hashlib,json
import numpy as np
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
q=P/'NATIVE_COLUMN_CHUNK_BRIDGE_RECEIPT.json';assert sha(q)=='a20b0fd7c4834c615da0d793341c91e6ed03df2c92a56de5abfd13c021424ab0'
a=json.loads(q.read_text());assert a['cold_reverse_replay']
def log(name):
 lines=[l.split('[STDOUT]: ')[-1] for l in (P/(name+'.log')).read_text().splitlines()];return [l for l in lines if l.startswith('ROW,') or l=='PASS']
assert log('volume_isolation')==log('volume_isolation_cold') and len(log('volume_isolation'))==9
rows=[];cold_count=0;total=0
for z in [-3000000,-3200000]:
 base=np.fromfile(P/'farlands_debug'/f'0_{z}_base_local0.states','>u4')
 fill=np.fromfile(P/'farlands_debug'/f'0_{z}_fill.states','>u4').reshape(16,16,384)[0,0]
 arrays={}
 for w in [1,16]:
  for beard in ['null','empty']:
   stem=f'{z}_{w}_{beard}';files={}
   for suffix in ['density','states']:
    f=P/'volume_isolation'/f'{stem}.{suffix}';c=P/'volume_isolation_cold'/f.name
    assert f.stat().st_size==1536 and f.read_bytes()==c.read_bytes()
    files[suffix]={'file':str(f.relative_to(P)),'sha256':sha(f),'bytes':f.stat().st_size};cold_count+=1;total+=f.stat().st_size
   db=np.fromfile(P/files['density']['file'],'>u4');d=db.view('>f4');s=np.fromfile(P/files['states']['file'],'>u4');arrays[w,beard]=(db,s)
   assert np.array_equal(s,base if w==1 else fill)
   nan=np.isnan(d);inf=np.isinf(d);finite=np.isfinite(d)
   result={'z':z,'width_x_and_z':w,'height':384,'beardifier':beard,'files':files,'positive_finite':int((finite&(d>0)).sum()),'zero_finite':int((finite&(d==0)).sum()),'negative_finite':int((finite&(d<0)).sum()),'nan':int(nan.sum()),'infinity':int(inf.sum()),'nan_raw_bits_hex':[f'{int(v):08x}' for v in np.unique(db[nan])],'finite_min':float(d[finite].min()),'finite_max':float(d[finite].max()),'base_state_id_differences':int((s!=base).sum()),'fill_state_id_differences':int((s!=fill).sum()),'state_ids':{str(int(v)):int(n) for v,n in zip(*np.unique(s,return_counts=True))}}
   assert sum(result[k] for k in ['positive_finite','zero_finite','negative_finite','nan','infinity'])==384
   if z==-3200000 and w==1:assert result['positive_finite']==299 and result['nan']==0
   else:assert result['positive_finite']==0 and result['nan']==320 and result['negative_finite']==64
   rows.append(result)
 for w in [1,16]:
  assert all(np.array_equal(x,y) for x,y in zip(arrays[w,'null'],arrays[w,'empty']))
r={'scope':'Pure official native NoiseChunk sampleVolume + aquifer at exact X=0; fixed seed20261230 and matched ON flags and Blender.empty. 2 anchor Z coordinates × 2 volume widths × 2 Beardifier parameters. Directly compared raw states to actual prior base-column and ProtoChunk doFill results. Width variation sufficient to reproduce difference only within this controlled fixture; exact internal origin of NaN/volume-dependent sampling unproven. No new chunk, client, traversal, render or visual endpoint.','parent_bridge_receipt_sha256':sha(q),'source_sha256':sha(P/'DensityVolumeIsolation.java'),'verifier_sha256':sha(P/'verify_density_volume.py'),'official_server_class_sha256':a['official_server_class_sha256'],'rows':rows,'null_vs_empty_raw_density_and_state_equal_all_4_pairs':True,'cold_fresh_recompile':{'raw_files_equal':cold_count,'bytes_equal':total,'log_rows_equal':9}}
(P/'NATIVE_DENSITY_VOLUME_ISOLATION_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS',cold_count,total)
