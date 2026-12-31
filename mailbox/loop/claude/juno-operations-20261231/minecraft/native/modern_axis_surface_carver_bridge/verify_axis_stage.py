from pathlib import Path
import struct,math,hashlib,json,csv,collections,sys
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar';assert sha(J)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
prior=P.parent/'modern_axis_higher_level_bridge/NATIVE_AXIS_HIGHER_LEVEL_BRIDGE_RECEIPT.json';pd=json.loads(prior.read_text())
plan=list(csv.DictReader(open(P/'PLAN.tsv'),delimiter='\t'));assert len(plan)==7
def parse(log):
 result={};states={};meta=None;done=set();passed=False
 for line in log.read_text().splitlines():
  q=line.split('[STDOUT]: ')[-1].split(',')
  if q[0]=='ANCHOR':result[q[1]]=q[2:]
  elif q[0]=='STATE':states[int(q[1])]=q[2].split(':')
  elif q[0]=='META':meta=q[1:]
  elif q[0]=='DONE':done.add(q[1])
  elif q[0]=='PASS':passed=True
 assert set(result)==done and len(done)==7 and passed
 return result,states,meta
def ri(path):return list(struct.unpack('>'+ 'I'*(path.stat().st_size//4),path.read_bytes()))
def cls(i,states):
 s=states[i];assert len(s)==7,s
 return 'air' if s[2]=='true' else 'water' if s[3]=='true' else 'lava' if s[4]=='true' else 'solid' if s[5]=='true' else 'other'
def stats(a,states):
 counts=collections.Counter();
 for i,n in collections.Counter(a).items():counts[cls(i,states)]+=n
 return dict(counts)
def changes(a,b,states):
 pairs=collections.Counter((u,v) for u,v in zip(a,b) if u!=v);c=collections.Counter()
 for (u,v),n in pairs.items():c[cls(u,states)+'→'+cls(v,states)]+=n
 return {'raw_state_changes':sum(pairs.values()),'solid_added':sum(n for (u,v),n in pairs.items() if cls(u,states)!='solid' and cls(v,states)=='solid'),'solid_removed':sum(n for (u,v),n in pairs.items() if cls(u,states)=='solid' and cls(v,states)!='solid'),'category_transitions':dict(c),'raw_transitions':{f'{u}:{v}':n for (u,v),n in pairs.items()}}
runs={}
for name,priorname in [('on','on_exact'),('off','off')]:
 result,states,meta=parse(P/(name+'.log'));assert meta[:2]==['true','true' if name=='on' else 'false'] and meta[3:5]==['-64','384'],meta
 pr={r['id']:r for r in pd['runs'][priorname]['rows']};rows=[]
 for r in plan:
  s,x,z,l=[int(r[k]) for k in ('seed','x','z','layer')];id=f'{s}_{x}_{z}';a=result[id]
  assert list(map(int,a[:5]))==[x,z,x//16*16,z//16*16,l] and a[5]==r['category']==pr[id]['category']
  assert a[6:]==[pr[id]['actual_layer30_bits'],pr[id]['actual_layer31_bits'],pr[id]['native_jagged_stack_bits']]
  f={k:P/name/(id+'.'+k) for k in ['fill','surface','carvers']};raw={k:ri(v) for k,v in f.items()};assert all(len(v)==98304 for v in raw.values())
  assert sha(f['fill'])==pr[id]['raw']['fill'] and f['fill'].read_bytes()==(P.parent/'modern_axis_higher_level_bridge'/priorname/(id+'.fill')).read_bytes()
  at=((x%16)*16+z%16)*384;anchor={k:v[at:at+384] for k,v in raw.items()}
  rows.append({'id':id,'category':r['category'],'prior_fill_exact':True,'full_chunk_counts':{k:stats(v,states) for k,v in raw.items()},'anchor_counts':{k:stats(v,states) for k,v in anchor.items()},'fill_to_surface':changes(raw['fill'],raw['surface'],states),'surface_to_carvers':changes(raw['surface'],raw['carvers'],states),'fill_to_carvers':changes(raw['fill'],raw['carvers'],states),'raw_sha256':{k:sha(v) for k,v in f.items()}})
 if len(sys.argv)>1:
  coldname=name+'_cold';cr,cs,cm=parse(P/(coldname+'.log'));assert cr==result and cs==states and cm==meta
  for f0 in (P/name).iterdir():assert f0.read_bytes()==(P/coldname/f0.name).read_bytes(),f0
 runs[name]={'meta':meta,'rows':rows,'log_sha256':sha(P/(name+'.log')),'state_registry':states}
pair_equal={}
for a,b in zip(runs['on']['rows'],runs['off']['rows']):
 assert a['id']==b['id'];pair_equal[a['id']]={k:a['raw_sha256'][k]==b['raw_sha256'][k] for k in ('fill','surface','carvers')}
print(json.dumps({'pair_stage_exact':pair_equal,'scope':'Exact official isolated native biome palette → doFill → buildSurface → generateCarvers with null WorldGenRegion; no structures/FULL or later stages, client, actual server/world, final level. Matched sole Farlands flag; selected anchors not representative. All initial fill raw arrays bound to frozen parent.','official_server_sha256':sha(J),'prior_receipt_sha256':sha(prior),'plan_sha256':sha(P/'PLAN.tsv'),'cold_exact':len(sys.argv)>1,'runs':runs},indent=2))
