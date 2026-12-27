import importlib.util,os,sys,json,subprocess,time,pathlib
P=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('j',P/'JUNO_V10_3_1.py');j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
d=pathlib.Path(sys.argv[1]).resolve();gate=pathlib.Path(sys.argv[2]).resolve();out=P/'evidence';out.mkdir(exist_ok=True)
meta=d/'meta.json';meta.write_text(json.dumps({'order':[str(i) for i in range(12)],'shake':0}))
env=dict(os.environ,GATE_V9='1',GATE_DUR_MIN='20',GATE_DUR_MAX='25')
rows=[]
for stem,demo,good in [('valid',None,True),('valid20',None,True),('valid25',None,True),('short_picture',None,False),('short_audio',None,False),('under20_picture',None,False),('late_audio',None,False),('missing_frame',None,False),('valid',(20,2),False)]:
 p=d/(stem+'.mp4')
 t=time.monotonic();r=subprocess.run([sys.executable,str(gate),str(p),str(meta),*map(str,demo or ())],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120)
 original_seconds=time.monotonic()-t
 try:
  t=time.monotonic();receipt=j.media_timeline(p,'shoebilly',env,demo);actual=True;why='accepted'
 except Exception as exc:actual=False;why=str(exc);receipt=None
 row=dict(case=stem if demo is None else 'invalid_demo',sha256=j.sha(p),expected=good,original_gate_exit=r.returncode,
          original_gate_seconds=round(original_seconds,3),new_timeline_seconds=round(time.monotonic()-t,3),
          new_timeline_pass=actual,reason=why,original_gate_output=r.stdout,receipt=receipt)
 rows.append(row);print(row['case'], 'old exit',r.returncode,'new',actual,why,flush=True)
 assert actual==good
(out/'media-regression.json').write_text(json.dumps(rows,indent=2))
