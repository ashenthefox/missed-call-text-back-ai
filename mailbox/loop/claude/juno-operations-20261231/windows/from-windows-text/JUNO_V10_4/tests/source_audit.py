"""Full byte read of every downloaded text/code blob, SHA verification against all three pinned trees.
No historical code is executed. Binary/large asset content and duplicate paths are counted transparently."""
import ast,hashlib,json,pathlib,collections,sys,zipfile,base64,io
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
trees={k:json.loads((root/(k+'.json')).read_bytes()) for k in ('up','eng','fork')}
matched={};locs={};stats=collections.Counter();parse_errors=[];dupes=[];versions={}
for k,t in trees.items():
 for r in t['tree']:
  if r['type']!='blob':continue
  p=root/k/r['path']
  if not p.is_file():continue
  b=p.read_bytes()
  h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
  if h!=r['sha'] or len(b)!=r['size']:stats['mismatch']+=1;continue
  if h in matched:continue
  matched[h]=len(b);locs[h]=k+'/'+r['path'];stats['bytes']+=len(b)
  try:s=b.decode('utf-8-sig');stats['utf8']+=1
  except UnicodeDecodeError:stats['non_utf8']+=1;continue
  stats['lines']+=len(s.splitlines())
  if p.suffix=='.py':
   stats['python']+=1
   try:a=ast.parse(s,filename=p.name);stats['python_ast_ok']+=1
   except SyntaxError as e:parse_errors.append((locs[h],e.lineno,e.msg));continue
   top=collections.Counter(x.name for x in a.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)))
   if any(n>1 for n in top.values()):dupes.append((locs[h],sorted((k,n) for k,n in top.items() if n>1)))
  elif p.suffix=='.json':
   stats['json']+=1
   try:json.loads(s);stats['json_ok']+=1
   except ValueError:stats['json_nonstandard']+=1
  elif p.suffix=='.jsonl':
   stats['jsonl']+=1
   try:
    for line in s.splitlines():
     if line.strip():json.loads(line)
    stats['jsonl_ok']+=1
   except ValueError:stats['jsonl_nonstandard']+=1
 # full pinned manifest coverage, including duplicate exact content
 rows=[]
 for r in t['tree']:
  if r['type']!='blob':continue
  rows.append({'path':r['path'],'git_blob':r['sha'],'bytes':r['size'],'status':'FULL_CONTENT_VERIFIED' if r['sha'] in matched else 'PENDING'})
 versions[k]={'commit':t['sha'],'blobs':len(rows),'rows':rows}
# Earlier branches may share content fetched later; recompute against final hash set.
unread_unique={}
for k,v in versions.items():
 for r in v['rows']:
  if r['git_blob'] in matched:r['status']='FULL_CONTENT_VERIFIED'
  else:r['status']='METADATA_ONLY';unread_unique.setdefault(r['git_blob'],r)
 v['verified']=sum(r['status']=='FULL_CONTENT_VERIFIED' for r in v['rows']);v['metadata_only']=v['blobs']-v['verified']
 # Exact path ledger, not a claim of human semantic review.
 (out/(k+'-inventory.json')).write_text(json.dumps(v,indent=1,ensure_ascii=False))
# Read embedded resource text completely and verify its existing archive hash.
v10=root/'up/mailbox/loop/claude/tool/JUNO_V10_1/JUNO_V10_1.py';a=ast.parse(v10.read_bytes())
v={n.targets[0].id:ast.literal_eval(n.value) for n in a.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('DATA_B64','DATA_SHA')}
raw=base64.b64decode(v['DATA_B64']);assert hashlib.sha256(raw).hexdigest()==v['DATA_SHA']
embedded=[]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 for f in z.infolist():
  b=z.read(f);row=dict(name=f.filename,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
  if f.filename.endswith(('.py','.json','.txt')):
   s=b.decode('utf-8');row['lines']=len(s.splitlines())
   if f.filename.endswith('.py'):ast.parse(s)
   if f.filename.endswith('.json'):json.loads(s)
   row['status']='FULL_TEXT_READ'
  else:row['status']='EMBEDDED_ASSET_HASH_VERIFIED'
  embedded.append(row)
summary=dict(note='Whole-file receipt and static scans, not a claim of human semantic analysis of every historical file. Binary media, game worlds, archive parts and private assets were not fetched; exact unread ledger supplied.',
 unique_verified=len(matched),unique_total=len(matched)+len(unread_unique),unique_metadata_only=len(unread_unique),
 read_stats=dict(stats),tree_summary={k:{p:v[p] for p in ('commit','blobs','verified','metadata_only')} for k,v in versions.items()},
 unread_extension_counts=dict(collections.Counter(pathlib.Path(v['path']).suffix.lower() for v in unread_unique.values())),
 historical_python_syntax_issues=parse_errors,duplicate_top_level_definitions=dupes,embedded=embedded)
(out/'source-audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in summary.items() if k not in ('historical_python_syntax_issues','duplicate_top_level_definitions','embedded')},indent=2))
