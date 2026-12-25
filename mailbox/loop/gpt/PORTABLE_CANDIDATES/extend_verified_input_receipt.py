"""Explicitly add one already-staged, owner-authorized same-hash clip to RUN.py input receipt."""
import json,sys,hashlib,pathlib,time,os
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def directory(p):
 if p.is_symlink() or not p.is_dir():raise ValueError('not ordinary directory')
 out={}
 for f in p.iterdir():
  if not f.is_file() or f.is_symlink():raise ValueError('unexpected entry '+f.name)
  if f.name.casefold() in {x.casefold() for x in out}:raise ValueError('case collision')
  out[f.name]=digest(f)
 return out
if len(sys.argv)!=3:sys.exit(__doc__)
E=pathlib.Path(sys.argv[1]).resolve();src=pathlib.Path(sys.argv[2]).resolve()
if not src.is_file() or src.is_symlink():sys.exit('STOP: source not ordinary')
p=E/'INPUT_SOURCE_MANIFEST.json'
if not p.is_file() or p.is_symlink():sys.exit('STOP: no existing trusted receipt')
raw=p.read_bytes();r=json.loads(raw);assert set(r)=={'input','songs'}
expected={k:{x['name']:x['sha256'] for x in r[k]} for k in r}
actual={k:directory(E/k) for k in r};h=digest(src)
if src.name in expected['input'] or src.name.casefold() in {x.casefold() for x in expected['input']}:sys.exit('STOP: name already in receipt')
want=expected['input']|{src.name:h}
if actual['input']!=want or actual['songs']!=expected['songs']:sys.exit('STOP: staged files differ beyond authorized one addition')
foot=json.load((E/'work/footage.json').open())
match=[f for f in foot if pathlib.Path(f['path'].replace('\\','/')).name==src.name]
if len(match)!=1:sys.exit('STOP: footage inventory missing or ambiguous')
staged=E/'input'/src.name
if digest(staged)!=h:sys.exit('STOP: staged SHA mismatch')
backup=E/'work'/('INPUT_SOURCE_MANIFEST.before.'+str(time.time_ns())+'.json')
with backup.open('xb') as f:f.write(raw)
r['input'].append({'name':src.name,'relative':src.name,'sha256':h})
tmp=E/('INPUT_SOURCE_MANIFEST.'+str(time.time_ns())+'.part')
with tmp.open('x',encoding='utf8') as f:json.dump(r,f,sort_keys=True)
if p.read_bytes()!=raw:sys.exit('STOP: manifest changed concurrently; original retained')
os.replace(tmp,p)
print('verified old inputs',len(expected['input']),'songs',len(expected['songs']),'new',src.name,h,'backup',backup.name)
