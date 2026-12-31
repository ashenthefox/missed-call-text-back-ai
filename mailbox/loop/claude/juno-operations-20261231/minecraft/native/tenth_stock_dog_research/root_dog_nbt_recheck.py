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

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=P/'NATIVE_BETA_WOLF_RECEIPT.json';d=json.loads(s.read_text())
a=P/'NATIVE_MODERN_WOLF_METADATA_CODEC_RECEIPT.json';m=json.loads(a.read_text())
assert len(d['native_raw_nbt'])==12 and len(d['rows'])==24 and len(m['rows'])==5
for x in d['native_raw_nbt']:
 f=P/x['native_file'];assert sha(f)==x['sha256']
 r=readnbt(f);assert r['id']=='Wolf' and r['Owner']==x['native_owner'] and r['Sitting']==x['native_sitting']
 assert not set(['UUID','CustomName','CollarColor','Tame'])&set(r)
for seed in (42,1337):
 rr={x['scenario']+':'+x['phase']:x for x in d['rows'] if x['seed']==seed}
 x=rr['same_texture_owner_alpha:after_native_restore'];y=rr['same_texture_owner_beta:after_native_restore'];z=rr['same_owner_distinct_wolf:after_native_restore']
 assert x['native_owner_string']==z['native_owner_string']!=y['native_owner_string']
 assert x['native_texture_path']==y['native_texture_path']==z['native_texture_path']
 assert len({x['native_runtime_entity_id'],y['native_runtime_entity_id'],z['native_runtime_entity_id']})==3
 assert not rr['owner_without_tame_flag_diagnostic:before_save']['native_tame_flag'] and rr['owner_without_tame_flag_diagnostic:after_native_restore']['native_tame_flag']
 assert rr['tame_flag_without_owner_diagnostic:before_save']['native_tame_flag'] and not rr['tame_flag_without_owner_diagnostic:after_native_restore']['native_tame_flag']
 for k in {x['scenario'] for x in rr.values()}:assert rr[k+':before_save']['native_runtime_entity_id']!=rr[k+':after_native_restore']['native_runtime_entity_id']
 q=P/f'beta_seed{seed}.log';assert sha(q)==d['native_logs'][q.name]
raw={}
for row in m['rows']:
 f=P/row['native_codec_nbt_file'];assert sha(f)==row['native_codec_nbt_sha256'];r=readnbt(f);assert r==row['raw_fields'];raw[row['scenario']]=r
x,y,z,w,j=[raw[k]for k in ('same_name_collar_a','same_name_collar_b','same_owner_distinct_dog','same_dog_recolored_renamed','missing_owner_default_collar')]
assert x['UUID']!=y['UUID'] and x['Owner']!=y['Owner'] and (x['CustomName'],x['CollarColor'])==(y['CustomName'],y['CollarColor'])
assert x['UUID']!=z['UUID'] and x['Owner']==z['Owner']
assert x['UUID']==w['UUID'] and x['Owner']==w['Owner'] and x['CustomName']!=w['CustomName'] and x['CollarColor']!=w['CollarColor']
assert 'Owner' not in j and 'CollarColor' not in j
out={'beta_source_sha256':sha(s),'modern_source_sha256':sha(a),'beta_native_saved_nbt_checked':12,'beta_native_readbacks_checked':24,'modern_staged_native_codec_nbt_checked':5,'scope':'Root independent NBT decoding of actual Beta saved native wolf and staged modern codec records, distinct versions. No modern actual Wolf or visible gameplay verified.'}
(P/'ROOT_DOG_IDENTITY_NBT_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
