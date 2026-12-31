from pathlib import Path
import json,hashlib,gzip,struct,io
P=Path(__file__).resolve().parent
def readnbt(path):
 b=path.read_bytes();raw=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert len(raw)<2_000_000
 f=io.BytesIO(raw)
 def get(n):
  assert 0<=n<=2_000_000;v=f.read(n);assert len(v)==n;return v
 def n(fmt):return struct.unpack('>'+fmt,get(struct.calcsize(fmt)))[0]
 def st():return get(n('H')).decode('utf8')
 def value(k,depth=0):
  assert depth<40
  if k in (1,2,3,4,5,6):return n({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[k])
  if k==7:return get(n('i'))
  if k==8:return st()
  if k==9:
   z=n('B');l=n('i');assert 0<=l<100000;return [value(z,depth+1)for _ in range(l)]
  if k==10:
   out={}
   while (z:=n('B'))!=0:
    name=st();assert name not in out;out[name]=value(z,depth+1)
   return out
  if k in (11,12):
   l=n('i');assert 0<=l<100000;return [n('i'if k==11 else'q')for _ in range(l)]
  raise AssertionError(k)
 assert n('B')==10;st();v=value(10);assert not f.read(1);return v

import csv
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=P/'NATIVE_AUTHORED_SHELTER_LEDGER_RECEIPT.json';d=json.loads(s.read_text())
a=P.parent/'tenth_stock_dog_research/modern_codec_data'
dogs=[readnbt(a/x) for x in ('same_name_collar_a.dat','same_name_collar_b.dat')]
A,B=[r['UUID'] for r in dogs];assert A!=B
assert sha(P/'native_shelter.log')==d['native_log_sha256']
assert len(d['rows'])==50
for run in ('run1','run2'):
 rows=[r for r in d['rows'] if r['run']==run];states=[]
 assert [r['seq'] for r in rows]==list(range(25))
 for x in rows:
  p=P/x['native_record_file'];assert sha(p)==x['native_record_sha256'];r=readnbt(p)
  assert r['run']==run and r['sequence']==x['seq'] and r['phase']==x['phase']
  assert r['authorized']==int(x['authorized_fictional']) and r['predicted_move']==int(x['predicted_move'])
  assert r['move_count']==x['authored_moves_total']
  for dog,key in zip(dogs,('DOG_A','DOG_B')):assert r[key]=={k:dog[k] for k in ('UUID','Owner','CollarColor','CustomName')}
  vals=[r.get(k) for k in ('REST_A','REST_B','SPARE')];assert sorted([v for v in vals if v is not None])==sorted([A,B]);states.append(vals)
  if x['seq']>0 and x['phase']!='AUTHORED_EXPLICIT_LEDGER_MOVE':assert vals==states[-2]
 assert states[0]==[A,B,None] and states[-1]==[B,A,None]
 writes=[x for x in rows if x['phase']=='AUTHORED_EXPLICIT_LEDGER_MOVE']
 assert len(writes)==3 and all(x['authorized_fictional'] for x in writes)
 assert len([x for x in rows if x['phase']=='OBSERVED_NATIVE_CODEC_LEDGER_READBACK' and not x['predicted_move']])==7
out={'source_sha256':sha(s),'native_codec_nbt_checked':50,'two_replicates':True,'explicit_fictional_moves':6,'rejected_events':14,'all_identity_fields_stable':True,'scope':'Root independently read all staged native codec NBT ledger records; no actual dog or movement.'}
(P/'ROOT_SHELTER_NBT_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
