import pathlib, tempfile, shutil, subprocess, json, ast
src=pathlib.Path('public_text').resolve()
with tempfile.TemporaryDirectory(prefix='kit_negative_') as td:
 k=pathlib.Path(td)/'Kit';shutil.copytree(src,k)
 tool=k/'2 Tools/kit.py'
 run=lambda *a:subprocess.run(['python',str(tool),*a],capture_output=True,text=True)
 # 1 Synthetic job with absence of real facts, voice, media, QA, consent, posted ID.
 d=k/'5 Jobs'/'Synthetic audit only';d.mkdir()
 (d/'job.json').write_text('{"lane":"shoebilly","name":"synthetic"}')
 (d/'1 facts.md').write_text('| deliberately invented test row | https://a.example.invalid/fake | https://b.example.invalid/fake | synthetic |')
 (d/'2 script.txt').write_text("Why is this box so strange?\nA secret event happens near the box, and nothing is actually measured.\nIt stops.")
 (d/'NOTES.md').write_text("Joke: placeholder")
 for fn in ['voice.wav','stills.jpg','final.mp4']:(d/fn).write_text('synthetic non-media placeholder')
 (d/'REVIEW stills.md').write_text('APPROVED\nno image here')
 (d/'judge.json').write_text('{"gates":{"only_fabricated_gate":"PASS"}}')
 (d/'red team.md').write_text('\n'.join(f'{i}. 0.0s placeholder' for i in range(1,11)))
 (d/'OWNER YES.txt').write_text('NO: synthetic denial, do not post')
 (d/'posted.json').write_text('invalid text containing "id"')
 for fn in ('result 3 days.md','result 7 days.md'):(d/fn).write_text('synthetic filler ' * 6)
 a=run('job','Synthetic audit only'); print('ATTACK 1 synthetic artifacts and NO consent: rc',a.returncode);print(a.stdout)
 (d/'judge.json').write_text('{"gates":{"all":"FAIL"}}');(d/'NOTES.md').write_text('Joke: placeholder\nOWNER ACCEPTS: no, do not publish')
 a=run('job','Synthetic audit only');print('ATTACK 2 negated override accepted:',[l for l in a.stdout.splitlines() if 'measured' in l or "owner's yes" in l])
 # 3 Save missing-file regression with created throwaway text. 
 p=k/'SYNTHETIC_DO_NOT_USE.txt';p.write_text('throwaway')
 a=run('save','synthetic isolated fixture baseline');print('ATTACK 3 initial save rc',a.returncode, a.stdout.strip().splitlines()[-1]);p.unlink()
 a=run('check');print('ATTACK 3 lost detection rc',a.returncode,[l for l in a.stdout.splitlines() if 'LOST' in l or 'KIT HAS' in l])
 a=run('save','synthetic isolated missing file test');print('ATTACK 3 save despite lost rc',a.returncode,a.stdout.strip().splitlines()[-1])
 # 4 parser only checks pattern despite no manifest or assets, covered root check. Test missing mandatory job checker rc0.
 a=run('job','plug');print('ATTACK 4 failure return code',a.returncode,[l for l in a.stdout.splitlines() if 'NEXT:' in l])
 # 5 check() notices changes, returns success. 
 (k/'1 Rules'/'09 Never do this.md').write_text('SYNTHETIC replacement, never use')
 a=run('check');print('ATTACK 5 changed rules check rc',a.returncode,[l for l in a.stdout.splitlines() if 'changed since' in l or 'KIT OK' in l])
 # 6 localize rerun only modifies new files, actual isolated stub.
 r=pathlib.Path(td)/'repo';e=pathlib.Path(td)/'engine'
 for path in ('export_v2/fox_kit/example','export_v2/fox_kit/gen4','export_v2/fox_kit/dl','export_v2/rerender/shoe','export_v2/shorts_export/tools'):(r/path).mkdir(parents=True,exist_ok=True)
 f=r/'export_v2/shorts_export/tools/align_words.py';f.write_text('# original stub\n            if not w.word.strip(): continue\n')
 loc=k/'2 Tools/localize.py'
 subprocess.run(['python',str(loc),str(r),str(e)],capture_output=True,text=True)
 dst=e/'shorts_export/tools/align_words.py';dst.write_text('# synthetic stale copy\n            if not w.word.strip(): continue\n')
 a=subprocess.run(['python',str(loc),str(r),str(e)],capture_output=True,text=True)
 print('ATTACK 6 stale localizer rerun rc',a.returncode, a.stdout.strip().replace('\n',' | '),'stale retained', 'or st / 16000' not in dst.read_text())
 # 7 machine gate logic isolated function from audited judge source, deliberately wrong size/format/tail/length.
 tree=ast.parse((k/'2 Tools'/'judge.py').read_text());node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='gates');ns={};exec(compile(ast.Module(body=[node],type_ignores=[]),'<reviewed gates only>','exec'),ns)
 m={'seconds':8,'first_change_s':1,'hook_end_s':1,'hook_words':5,'words_per_s':3.2,'max_pause_s':.4,'longest_still_s':0,'lufs':-16,'true_peak_db':-1.2,'width':320,'height':240,'fps':15,'tail':3,'black_frames':50}
 print('ATTACK 7 deliberately wrong technical metadata / gate()',ns['gates'](m))
 # 8 ledger checker can be fooled by synthetic records only, no network or production evidence.
 x=k/'synthetic_ledger.jsonl'
 rows=[]
 for lvl,n in [('nano',30),('micro',12),('mid',6),('massive',2)]:
  for j in range(n):
   i=len(rows);rows.append({'id':str(i),'level':lvl,'decision':f'SYNTHETIC item {i}','options':['a','b','c'],'chosen':'a','why_not':'placeholder','attack':'This is a synthetic placeholder rather than actual thinking','proves_wrong':'1 fake number','check_by':'never','evidence':[{'type':'url','ref':f'https://example.invalid/test{i%8}','accessed':'fabricated'}]})
 x.write_text('\n'.join(json.dumps(z) for z in rows))
 a=subprocess.run(['python',str(k/'2 Tools/check_ledger.py'),str(x)],capture_output=True,text=True)
 print('ATTACK 8 dummy ledger not real evidence rc',a.returncode,a.stdout.strip())
