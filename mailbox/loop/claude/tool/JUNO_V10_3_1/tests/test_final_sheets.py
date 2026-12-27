import importlib.util,os,sys,json,subprocess,tempfile,pathlib,shutil
P=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('j',P/'JUNO_V10_3_1.py');j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
d=pathlib.Path(sys.argv[1]).resolve()
def ff(*args):subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
j.JUNO=d;j.ROOT=d/'ctl';j.X=d/'shorts';j.LOG=j.ROOT/'log';j.RENDER=sys.executable
j.ROOT.mkdir(exist_ok=True);(j.X/'out').mkdir(parents=True,exist_ok=True)
(j.X/'out'/'sqameta_meta.json').write_text('{"demo":[3,4]}')
portrait=d/'portrait.mp4';landscape=d/'landscape.mp4'
if not portrait.exists():
 ff('-i',d/'valid.mp4','-vf','scale=1080:1920','-c:v','libx264','-preset','ultrafast','-threads','4','-crf','26','-c:a','copy',portrait)
editportrait=d/'editportrait.mp4'
if not editportrait.exists():
 ff('-i',portrait,'-vf','hflip','-c:v','libx264','-preset','ultrafast','-threads','4','-crf','26','-c:a','copy',editportrait)
if not landscape.exists():
 ff('-f','lavfi','-i','testsrc2=size=640x360:rate=30:duration=8','-i',d/'tone.m4a','-t','8','-vf','scale=1280:720','-c:v','libx264','-preset','ultrafast','-threads','4','-c:a','aac',landscape)
rows=[]
for lane,movie,n in [('shoebilly',d/'valid.mp4',1260),('ashen',portrait,1260),('edit',editportrait,1260),('minecraft',landscape,240)]:
 r=j.final_sheet(lane,'qameta',movie,dict(os.environ));assert r['decoded']==n
 assert r['opening'][0]==0 and r['ending'][-1]==n-1 and len(r['ending'])==60
 qa=j.ROOT/'FINAL_QA'/lane/'qameta'/r['video_sha256']/'validated.json'; receipt=json.loads(qa.read_text());assert receipt['audio_decoded'] is True
 rows.append(dict(receipt_sha256=j.sha(qa),lane=lane,synthetic=True,frames=r['decoded'],size=r['size'],fps=r['fps'],opening=len(r['opening']),ending=len(r['ending']),video_sha256=r['video_sha256'],sheet_sha256=r['sheet_sha256']))
 print(lane,'PASS',r['size'],r['fps'],r['decoded'],flush=True)
(P/'evidence').mkdir(exist_ok=True)
(P/'evidence'/'final-sheets.json').write_text(json.dumps(rows,indent=2))
