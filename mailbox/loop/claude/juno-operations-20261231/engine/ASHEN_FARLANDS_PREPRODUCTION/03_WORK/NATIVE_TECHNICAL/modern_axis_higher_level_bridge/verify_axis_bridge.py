from pathlib import Path
import struct,math,hashlib,json,csv,collections,sys
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=P.parent/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar'
assert sha(J)=='18d6ad2986227ea55eb18f8ee6929999a4c48c0bbd623c36af3d2f64d3180e4a'
prior=P.parent/'modern_lerp_axis_falsification/NATIVE_LERP_AXIS_FALSIFICATION_RECEIPT.json'
pd=json.loads(prior.read_text());prd={(r['seed'],r['x'],r['z'],r['layer']):r for r in pd['nonfinite_rows']+pd['finite_rows']}
plan=list(csv.DictReader(open(P/'PLAN.tsv'),delimiter='\t')); assert len(plan)==12
def parse(log):
 result={};states={};meta=None;done=set();passed=False
 for line in log.read_text().splitlines():
  q=line.split('[STDOUT]: ')[-1].split(',')
  if q[0]=='ANCHOR':result[q[1]]=q[2:]
  elif q[0]=='STATE':states[int(q[1])]=q[2].split(':')
  elif q[0]=='META':meta=q[1:]
  elif q[0]=='DONE':done.add(q[1])
  elif q[0]=='PASS':passed=True
 assert set(result)==done and len(done)==12 and passed
 return result,states,meta
def ri(path):return list(struct.unpack('>'+ 'I'*(path.stat().st_size//4),path.read_bytes()))
def f(v):return struct.unpack('>f',struct.pack('>I',v))[0]
def c(v):return 'NaN' if math.isnan(v) else ('+Inf' if v>0 else '-Inf') if math.isinf(v) else 'positive' if v>0 else 'negative' if v<0 else 'zero'
def classify(a,states):
 counts=collections.Counter()
 for i in a:
  s=states[i];assert len(s)==7,s
  counts['air' if s[2]=='true' else 'water' if s[3]=='true' else 'lava' if s[4]=='true' else 'solid' if s[5]=='true' else 'other']+=1
 return dict(counts)
runs={}
for name in ('on_exact','off'):
 result,states,meta=parse(P/(name+'.log'));assert meta[:2]==['true','true' if name=='on_exact' else 'false'] and meta[3:5]==['-64','384'],meta
 rows=[]
 for r in plan:
  s,x,z,l=[int(r[k]) for k in ('seed','x','z','layer')];id=f'{s}_{x}_{z}';a=result[id]
  assert list(map(int,a[:5]))==[x,z,x//16*16,z//16*16,l] and a[5]==r['category']
  p=prd[s,x,z,l];expected=p['scalar_bits']
  if name=='on_exact':assert a[6+l-30]==expected,(id,l,a,expected)
  base=ri(P/name/(id+'.base'));fill=ri(P/name/(id+'.fill'));d1=ri(P/name/(id+'.density1'));d16=ri(P/name/(id+'.density16'))
  assert len(base)==len(d1)==len(d16)==384 and len(fill)==98304
  at=((x%16)*16+z%16)*384;fc=fill[at:at+384]
  for i in set(base+fill):assert i in states
  row={'id':id,'selected_layer':l,'category':r['category'],'prior_selected_layer_bits':expected,'actual_layer30_bits':a[6],'actual_layer31_bits':a[7],'native_jagged_stack_bits':a[8],'native_jagged_stack_class':c(f(int(a[8],16))),'density1':dict(collections.Counter(c(f(v)) for v in d1)),'density16':dict(collections.Counter(c(f(v)) for v in d16)),'density1_vs16_raw_diffs':sum(a!=b for a,b in zip(d1,d16)),'base':classify(base,states),'fill_anchor':classify(fc,states),'fill_chunk':classify(fill,states),'base_vs_fill_anchor_raw_diffs':sum(a!=b for a,b in zip(base,fc)),'raw':{ext:sha(P/name/(id+'.'+ext)) for ext in ('base','fill','density1','density16')}}
  rows.append(row)
 runs[name]={'meta':meta,'rows':rows,'log_sha256':sha(P/(name+'.log'))}
 if len(sys.argv)>1:
  coldname=name+'_cold';cr,cs,cm=parse(P/(coldname+'.log'));assert cr==result and cs==states and cm==meta
  for f0 in (P/name).iterdir():assert f0.read_bytes()==(P/coldname/f0.name).read_bytes(),f0
print(json.dumps({'scope':'Isolated pure native final density sampling width1 exact anchor and width16 aligned actual chunk, native base column, independently created isolated ProtoChunk initial native doFill only, matched master debug sole Farlands toggle. No FULL, actual game/client or world, no implication from constituent alone. Raw state IDs and density bits independently decoded.','official_server_sha256':sha(J),'prior_axis_receipt_sha256':sha(prior),'plan_sha256':sha(P/'PLAN.tsv'),'cold_exact':len(sys.argv)>1,'runs':runs},indent=2))
