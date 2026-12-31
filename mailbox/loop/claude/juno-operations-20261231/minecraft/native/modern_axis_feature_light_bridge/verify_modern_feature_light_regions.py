#!/usr/bin/env python3
"""Independently decode official RegionFile diagnostics; reject as full-world proof."""
import collections,csv,hashlib,json,pathlib,struct,sys
from read_native_chunks import region_chunk,unpack_section,measure_modern,Invalid,AIR,FLUID
P=pathlib.Path
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(log,folder):
 rows=list(csv.reader(log.read_text().splitlines()))
 state={int(r[1]):r[2] for r in rows if r and r[0]=='STATE_ID'}
 assert len(state)>1000
 propslog=folder.parent/'NATIVE_MODERN_STATE_PROPERTY_REGISTRY.log';full={};defaults={}
 for r in csv.reader(propslog.read_text().splitlines()):
  if r and r[0]=='STATE_PROPERTY':
   _,sid,name,fields,default=r; prop=dict(item.split('=',1) for item in fields.split(';') if item);full[int(sid)]=(name,prop)
   if default=='true':assert name not in defaults;defaults[name]=prop
 assert set(full)==set(state) and all(name==state[sid] and name in defaults for sid,(name,_) in full.items())
 result=[]
 for r in rows:
  if not r or r[0]!='SAVE_ROW':continue
  seed,dim,x,z,mn,h=r[1:7];x,z,mn,h=map(int,(x,z,mn,h))
  case=next(q for q in folder.iterdir() if q.is_dir() and q.name.startswith(seed+'_'+dim+'_') and abs(x-int(q.name.split('_')[-2]))<=16 and abs(z-int(q.name.split('_')[-1]))<=16)
  prefix=f'{x}_{z}';pre=(case/(prefix+'.pre.states')).read_bytes();post=(case/(prefix+'.post.states')).read_bytes();parsed=(case/(prefix+'.parsed.states')).read_bytes();light=(case/(prefix+'.light.bytes')).read_bytes()
  assert len(pre)==len(post)==len(parsed)==h*256*4 and len(light)==h*256*2 and post==parsed
  assert [sha(pre),sha(post),sha(parsed),sha(light)]==[r[8],r[9],r[11],r[12]]
  assert sum(a!=b for a,b in zip(struct.iter_unpack('>I',pre),struct.iter_unpack('>I',post)))==int(r[10])
  root,receipt=region_chunk(case/'region',x//16,z//16,False)
  assert root['DataVersion']==5018 and root['xPos']==x//16 and root['zPos']==z//16
  assert root['Status'].split(':')[-1]==r[7].split(':')[-1] and root['Status'].split(':')[-1] in ('features','terrain')
  assert not root.get('isLightOn',0)
  try:measure_modern(root,x//16,z//16,dim,5018)
  except Invalid as e:assert 'Status not FULL' in str(e)
  else:raise AssertionError('partial status accepted')
  sections={s['Y']:s for s in root['sections']};by={y:unpack_section(s,True) for y,s in sections.items() if 'block_states' in s}
  assert set(by)==set(range(mn//16,(mn+h)//16))
  counts=collections.Counter();light_checks=0
  for i,(sid,) in enumerate(struct.iter_unpack('>I',post)):
   lx=i//(h*16);lz=(i//h)%16;wy=mn+i%h;sy,ly=divmod(wy,16);k=ly*256+lz*16+lx
   name,encoded=by[sy][k];assert name==state[sid],(case,prefix,lx,wy,lz,name,state[sid]);counts[name]+=1
   reconstructed={**defaults[name],**dict(encoded)};assert reconstructed==full[sid][1],(case,prefix,lx,wy,lz,name,reconstructed,full[sid][1])
   for j,key in enumerate(('BlockLight','SkyLight')):
    if key in sections[sy]:
     b=sections[sy][key];assert len(b)==2048
     assert ((b[k//2]>>(4*(k%2)))&15)==light[2*i+j],(case,prefix,key,lx,wy,lz)
     light_checks+=1
  assert max(light[::2])==int(r[15]) and max(light[1::2])==int(r[16]);assert max(light)<=15
  saved_counts={k:int(v) for k,v in (item.rsplit('=',1) for item in r[-1].split(';'))}
  assert saved_counts==dict(counts)
  result.append({'seed':int(seed),'dimension':dim,'x':x,'z':z,'case':case.name,'status':root['Status'],'state_names_independent_checked':len(post)//4,'state_properties_independent_checked':len(post)//4,'light_nibbles_independent_checked':light_checks,'non_air_nonfluid':sum(v for k,v in counts.items() if k not in AIR|FLUID),'fluid':sum(v for k,v in counts.items() if k in FLUID),'changed_native_ids':int(r[10]),'region_receipt':receipt,'strict_full_status_rejected':True})
 assert result
 return result
if __name__=='__main__':
 d=P(sys.argv[1]);out=P(sys.argv[2]);items=verify(d.with_suffix('.log'),d);summary={'scope':'independent MCA block-name and saved light-nibble decoding with exact state properties independently verified via official ID/default registry dump and raw state-ID roundtrip hash checked; not FULL/world/server/client','rows':items,'chunks':len(items),'state_names_checked':sum(x['state_names_independent_checked'] for x in items),'light_nibbles_checked':sum(x['light_nibbles_independent_checked'] for x in items),'state_properties_checked':sum(x['state_properties_independent_checked'] for x in items)}
 out.write_text(json.dumps(summary,indent=2)+'\n');print({k:v for k,v in summary.items() if k!='rows'})
