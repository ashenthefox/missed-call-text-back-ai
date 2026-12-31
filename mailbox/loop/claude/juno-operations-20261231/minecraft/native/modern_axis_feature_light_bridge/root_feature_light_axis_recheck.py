import hashlib,struct,io,gzip,zlib,json,math,collections,csv
from pathlib import Path
p=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
def parse(b):
 f=io.BytesIO(b)
 def read(n):
  assert n>=0;v=f.read(n);assert len(v)==n
  return v
 def num(c):return struct.unpack('>'+c,read(struct.calcsize('>'+c)))[0]
 def string():return read(num('H')).decode('utf8')
 def value(t):
  if t in range(1,7):return num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return read(num('i'))
  if t==8:return string()
  if t==9:
   a=num('B');n=num('i');assert 0<=n<1000000
   return [value(a)for _ in range(n)]
  if t==10:
   q={}
   while (i:=num('B')):
    k=string();assert k not in q;q[k]=value(i)
   return q
  if t in (11,12):
   n=num('i');assert 0<=n<1000000
   return [num('i'if t==11 else'q')for _ in range(n)]
  raise AssertionError(t)
 assert num('B')==10;name=string();d=value(10);assert f.read()==b'';return d


src=p/'forward_receipt.json';r=json.loads(src.read_text());parent=p.parent/'modern_axis_surface_carver_bridge'
registry={};defaults={}
for row in csv.reader((p/'NATIVE_MODERN_STATE_PROPERTY_REGISTRY.log').read_text().splitlines()):
 if row and row[0]=='STATE_PROPERTY':
  _,id,name,fields,default=row;prop=dict(x.split('=',1)for x in fields.split(';')if x);registry[int(id)]=(name,prop)
  if default=='true':assert name not in defaults;defaults[name]=prop
assert len(registry)>1000
def payload(file,cx,cz):
 b=file.read_bytes();assert len(b)%4096==0
 i=(cx%32)+(cz%32)*32;a=int.from_bytes(b[i*4:i*4+4],'big');off=a>>8;n=a&255;assert off>=2 and off+n<=len(b)//4096 and n>0
 h=off*4096;size=int.from_bytes(b[h:h+4],'big');typ=b[h+4];assert 0<size<=n*4096-4 and typ in (1,2)
 raw=(gzip.decompress if typ==1 else zlib.decompress)(b[h+5:h+4+size]);return parse(raw),sha(raw)
def section_values(sec):
 bs=sec['block_states'];ps=bs['palette'];assert len(ps)>=1
 pal=[]
 for x in ps:
  if isinstance(x,str):name=x;props={}
  elif set(x)=={''}:name=x[''];props={}
  elif 'id'in x:name=x['id'];props=x.get('properties',{})
  else:name=x['Name'];props=x.get('Properties',{})
  assert isinstance(name,str)and name in defaults and isinstance(props,dict)
  pal.append((name,{**defaults[name],**props}))
 if len(ps)==1:return [pal[0]]*4096
 bits=max(4,(len(ps)-1).bit_length());n=64//bits;data=bs['data'];assert len(data)==(4096+n-1)//n;v=[]
 for i in range(4096):
  j=(data[i//n]>>((i%n)*bits))&((1<<bits)-1);assert j<len(pal);v.append(pal[j])
 return v
rows=[]
for mode,rr in r['runs'].items():
 for row in rr['rows']:
  seed,x,z=map(int,row['id'].split('_'));f=p/mode/f'{seed}_overworld_{x}_{z}';prefix=f'{x}_{z}'
  raw={k:(f/(prefix+'.'+k)).read_bytes()for k in row['raw']}
  assert all(sha(b)==row['raw'][k]for k,b in raw.items())and raw['pre.states']==(parent/mode/(row['id']+'.carvers')).read_bytes()and raw['post.states']==raw['parsed.states']
  pre=[v[0]for v in struct.iter_unpack('>I',raw['pre.states'])];post=[v[0]for v in struct.iter_unpack('>I',raw['post.states'])];assert len(pre)==len(post)==98304 and len(raw['light.bytes'])==98304*2
  changes=sum(x!=y for x,y in zip(pre,post));assert changes==row['independent']['changed_native_ids']
  count=collections.Counter(registry[v][0]for v in post)
  file=next((f/'region').glob('*.mca'));nbt,nh=payload(file,x//16,z//16);assert nh==row['independent']['region_receipt']['chunk_nbt_sha256'] and nbt['DataVersion']==5018 and nbt['xPos']==x//16 and nbt['zPos']==z//16
  assert nbt['Status'].split(':')[-1]=='features' and not nbt.get('isLightOn',0)
  sections={u['Y']:u for u in nbt['sections']};secvals={k:section_values(v)for k,v in sections.items()if 'block_states'in v};assert set(secvals)==set(range(-4,20))
  lightchecks=0
  for i,id in enumerate(post):
   xlocal=i//(384*16);zlocal=(i//384)%16;Y=-64+i%384;sy,ly=divmod(Y,16);k=ly*256+zlocal*16+xlocal
   assert secvals[sy][k]==registry[id]
   for j,name in enumerate(('BlockLight','SkyLight')):
    if name in sections[sy]:
     b=sections[sy][name];assert len(b)==2048 and ((b[k//2]>>(4*(k%2)))&15)==raw['light.bytes'][2*i+j]
     lightchecks+=1
  assert lightchecks==row['independent']['light_nibbles_independent_checked']
  rows.append({'mode':mode,'id':row['id'],'category':row['category'],'parent_carver_exact':True,'actual_post_changes':changes,'actual_state_name_properties_checks':len(post),'saved_light_nibble_checks':lightchecks,'native_status':nbt['Status'],'native_isLightOn_false':True,'state_counts':dict(count),'native_feature_meta_fields':row['feature_meta'],'native_mca_nbt_payload_sha256':nh})
assert len(rows)==8 and all(row['actual_state_name_properties_checks']==98304 for row in rows)
result={'forward_source_receipt_sha256':sha(src.read_bytes()),'stage_cases':len(rows),'state_name_and_property_checks':sum(x['actual_state_name_properties_checks']for x in rows),'saved_light_nibble_checks':sum(x['saved_light_nibble_checks']for x in rows),'rows':rows,'scope':'Independent Python parser actual native partial MCA state properties and saved light nibbles, exact pre-carver bridge. Only isolated native bounded adapter; strict FULL rejected and isLightOn false, not actual world/client.'}
(p/'ROOT_FEATURE_LIGHT_AXIS_RECHECK.json').write_text(json.dumps(result,indent=2)+'\n')
print({k:v for k,v in result.items()if k!='rows'});print([(x['mode'],x['category'],x['actual_post_changes'])for x in rows])
