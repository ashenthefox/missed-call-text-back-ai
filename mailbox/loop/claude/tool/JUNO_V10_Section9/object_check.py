from pathlib import Path
import sys,shutil,tempfile,os
import JUNO_V10 as j
x=Path(sys.argv[1]).absolute()
with tempfile.TemporaryDirectory(prefix='Juno obj thử ') as t:
    j.JUNO=Path(t);j.ROOT=j.JUNO/'rt';j.X=j.ROOT/'x';j.LOG=j.ROOT/'log';j.RENDER=Path(sys.executable)
    for sub in ['scripts','tools','mc','fonts','assets']:shutil.copytree(x/sub,j.X/sub)
    (j.X/'out').mkdir()
    d=j.create_job('shoebilly','nye');shutil.copytree(x/'examples/nye_vo',j.X/'nye_vo')
    # Timing fixture only. Silent placeholder is never used to render pictures.
    (j.X/'nye_vo/vo.wav').write_bytes(bytes(44))
    key=j.source_hashes('nye');j.record_pair(dict(key,reviewed=True))
    j.record(d/'prep.json',dict(source=key,done=['gate','lines','voice','words']))
    j.check_storage=lambda *_:None;j.require_read=lambda *_:None
    j.run_owner=lambda a,e:j.run([sys.executable,j.X/'tools/cycle.py',*a[2:]],e,cwd=j.X)
    j.stills('shoebilly','nye',dict(os.environ,PY_BPY=sys.executable))
    proof=Path(__file__).parent/'proof'
    shutil.copyfile(j.X/'nye_sheet.jpg',proof/'object-timing-fixture.jpg')
    print('PASS native plan + Blender + contact sheet',j.readrec(d/'review-request.json')['shots'])
