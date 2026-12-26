"""Integration test uses actual rig.py dispatch with synthetic picture and tone, no gameplay."""
import JUNO_V10 as j
from pathlib import Path
import sys,os,tempfile,json
rig=Path(sys.argv[1]).absolute()
with tempfile.TemporaryDirectory(prefix='Juno thử ') as root:
    j.JUNO=Path(root);j.W=j.ROOT=j.JUNO/'work';j.LOG=j.ROOT/'test.log';j.RENDER=Path(sys.executable)
    game=j.W/'minecraft';cut=game/'rig/cut';cut.mkdir(parents=True)
    (cut/'eng.py').write_text("""import subprocess
def render(path):
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','testsrc2=size=1280x720:rate=30','-t','8','-threads','2','-preset','ultrafast',path],check=True)
""")
    (cut/'mix.py').write_text("""import subprocess
def mix(path):
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','sine=frequency=440','-t','8',path],check=True)
""")
    d=j.create_job('minecraft','example')
    a,b=j.scripts('minecraft','example')
    a.write_text("from pathlib import Path;Path('ran').write_text('verified')")
    b.write_text("from pathlib import Path;assert Path('../ran').read_text()=='verified'")
    j.register_local('minecraft','example',j.script_id('minecraft','example'))
    j.exact_source=lambda rel:rig
    j.require_read=lambda lane:None
    j.run_owner=lambda args,env:j.run([sys.executable,rig,args[1],game,*args[2:]],env)
    for mode in ['film-job','cut-job']:j.minecraft_job(mode,'example',dict(os.environ))
    data=json.loads(next(j.ROOT.rglob('frames.json')).read_bytes())
    assert data['size']==[1280,720] and data['decoded']==240
    print('PASS actual rig, test modules only. 240 decoded 1280x720')
