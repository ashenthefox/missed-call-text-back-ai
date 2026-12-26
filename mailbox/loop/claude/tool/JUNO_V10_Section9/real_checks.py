import JUNO_V10 as j
import sys,os,json,subprocess,tempfile
from pathlib import Path
j.X=Path(sys.argv[1]).absolute()
j.RENDER=Path(sys.executable)
with tempfile.TemporaryDirectory(prefix="Juno kiểm tra ") as t:
    j.JUNO=Path(t);j.ROOT=j.JUNO/'root';j.LOG=j.ROOT/'log'
    video=Path(t)/'test.mp4';meta=Path(t)/'meta.json'
    meta.write_text(json.dumps({'order':list(range(12))}))
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=180x320:rate=60','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-af','volume=5dB','-vf','scale=540:960','-c:v','libx264','-preset','ultrafast','-threads','3','-t','21',str(video)],check=True)
    for lane in ['baseline','shoebilly','ashen']:
        print('GATE',lane,flush=True)
        r=subprocess.run([j.RENDER,j.X/'scripts/gate60.py',video,meta],env=j.lane_env(lane,os.environ))
        res=json.loads(Path(str(video)+'.gate.json').read_bytes())
        assert res['duration_26_48']==(lane!='baseline') and (lane=='baseline' or res['cadence_v9'])
        assert (r.returncode==0)==(lane!='baseline')
    from shutil import copyfile
    copyfile(sys.argv[2],video)
    data=j.final_sheet('edit','inspection',video,dict(os.environ))
    assert data['opening']==list(range(420)) and data['ending']==list(range(data['decoded']-60,data['decoded']))
    for f in (j.ROOT/'FINAL_QA').rglob('*.*'):copyfile(f,Path(__file__).parent/'proof'/('reference-'+f.name))
    print('PASS real reference decode',data['decoded'],data['ending'][0],data['ending'][-1])
