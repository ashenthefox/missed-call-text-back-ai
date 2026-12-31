from pathlib import Path
import csv,json,struct,collections,hashlib,sys
from verify_modern_feature_light_regions import verify
from read_native_chunks import region_chunk
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(J)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
pr=P.parent/'modern_axis_surface_carver_bridge/NATIVE_AXIS_SURFACE_CARVER_RECEIPT.json';prior=json.loads(pr.read_text())
plan=list(csv.DictReader(open(P/'PLAN.tsv'),delimiter='\t'));assert len(plan)==4
def parse(log):
 data=collections.defaultdict(dict);meta=None
 for line in log.read_text().splitlines():
  q=line.split('[STDOUT]: ')[-1].split(',')
  if q[0]=='NATIVE_META':meta=q[1:]
  if q[0]=='FEATURE_ID':data[(int(q[1]),int(q[3]),int(q[4]))].setdefault('FEATURE_ID',[]).append(q[5:])
  if q[0] in ['FEATURE_HOLD','FAILED_ATTEMPT','FEATURE_META','SAVE_ROW','CASE_COMPLETE']:
   key=(int(q[1]),int(q[3]),int(q[4]));data[key][q[0]]=q[5:]
 assert len(data)==4
 return data,meta
runs={}
for mode in ['on','off']:
 data,meta=parse(P/(mode+'.log'));assert meta[0:2]==['true','true' if mode=='on' else 'false'] and meta[-1]=='false'
 # Existing independent verifier uses standard raw rows, accepts exact only; native stdout timestamps mostly not attached to typed rows.
 independent=verify(P/(mode+'.log'),P/mode);assert len(independent)==4
 rows=[];pp={r['id']:r for r in prior['runs'][mode]['rows']}
 for r in plan:
  s,x,z=(int(r[k]) for k in ['seed','x','z']);id=f'{s}_{x}_{z}';f=P/mode/f'{s}_overworld_{x}_{z}';prefix=f'{x}_{z}';dd=data[s,x,z];d0=f/(prefix+'.pre.states');d1=f/(prefix+'.post.states');lp=f/(prefix+'.light.bytes')
  assert d0.read_bytes()==(P.parent/'modern_axis_surface_carver_bridge'/mode/(id+'.carvers')).read_bytes() and sha(d0)==pp[id]['raw_sha256']['carvers']
  ok=dd['FEATURE_META'][0]=='true'
  assert dd['CASE_COMPLETE'][0:3]==['25','1','true' if ok else 'false']
  if not ok:assert 'FEATURE_HOLD' in dd and 'FAILED_ATTEMPT' in dd and d0.read_bytes()==d1.read_bytes()
  else:assert dd['FEATURE_META'][1]=='9'
  rows.append({'id':id,'category':r['category'],'prior_carver_exact':True,'decorated':ok,'hold_reason':dd.get('FEATURE_HOLD'),'failed_attempt':dd.get('FAILED_ATTEMPT'),'feature_meta':dd['FEATURE_META'],'save_row':dd['SAVE_ROW'],'raw':{k:sha(f/(prefix+'.'+k)) for k in ['pre.states','post.states','parsed.states','light.bytes']},'independent':next(a for a in independent if a['seed']==s and a['x']==x and a['z']==z)})
 runs[mode]={'meta':meta,'rows':rows,'log_sha256':sha(P/(mode+'.log'))}
 if len(sys.argv)>1:
  cm=mode+'_cold';cd,mt=parse(P/(cm+'.log'));assert mt==meta
  for key in data:
   for field in ['FEATURE_HOLD','FAILED_ATTEMPT','FEATURE_META','SAVE_ROW','FEATURE_ID']:assert data[key].get(field)==cd[key].get(field),(key,field)
  # native RegionFile timestamps may legitimately differ; separately decode cold saved chunk fields and raw arrays, assert exact all payloads except outer inode and header timestamps.
  ci=verify(P/(cm+'.log'),P/cm);assert len(ci)==4
  for r in rows:
   seed,x,z=r['id'].split('_');f=P/mode/f'{seed}_overworld_{x}_{z}';g=P/cm/f.name
   for k in r['raw']:assert (f/(f'{x}_{z}.'+k)).read_bytes()==(g/(f'{x}_{z}.'+k)).read_bytes()
   fr,fi=region_chunk(f/'region',int(x)//16,int(z)//16,False);gr,gi=region_chunk(g/'region',int(x)//16,int(z)//16,False)
   r['cold_semantic_nbt_equal']=fr==gr;r['cold_nbt_differing_root_keys']=sorted(k for k in set(fr)|set(gr) if fr.get(k)!=gr.get(k));r['cold_uncompressed_nbt_sha_equal']=fi['chunk_nbt_sha256']==gi['chunk_nbt_sha256']
print(json.dumps({'scope':'Existing strict bounded native WorldGenLevel feature adapter, unsupported dependencies fail closed with regenerated exact terrain; native bounded light and native partial MCA serialization/readback. No structures/actual ServerLevel/POI/entities/tickets/pre-feature fabricated light/full status/actual client. Radius2 true native 25 chunks, nine attempted feature chunks, one exported center.','official_server_sha256':sha(J),'prior_carver_receipt_sha256':sha(pr),'native_state_registry_log_sha256':sha(P/'NATIVE_MODERN_STATE_PROPERTY_REGISTRY.log'),'plan_sha256':sha(P/'PLAN.tsv'),'cold_exact':len(sys.argv)>1,'runs':runs},indent=2))
