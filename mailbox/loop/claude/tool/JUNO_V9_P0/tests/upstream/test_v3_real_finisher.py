# Real cycle.py finish + real assembler + real gate; kill it after the PNG->JPG step, run again, frames must not be redrawn.
import importlib.util,sys,json,pathlib,subprocess,os,shutil
sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
X=pathlib.Path.cwd();j.X=X;j.ROOT=X/'ctl';j.ROOT.mkdir(exist_ok=True);j.LOG=j.ROOT/'log';j.RENDER=sys.executable
j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:{'h':1}
sh=lambda *a:subprocess.run(a,check=True,capture_output=True)
renders=[];fail=['late']
def owner(a,env,*k,**kw):
    if a[-1]=='all-pre':
        v=X/'t_vo';v.mkdir();(X/'out').mkdir(exist_ok=True)
        sh('ffmpeg','-y','-v','error','-f','lavfi','-i','sine=f=220:d=2',str(v/'vo.wav'))
        (v/'timings.json').write_text(json.dumps([{'id':'a','start':0,'end':2,'text':'test words here'}]));(v/'words.json').write_text(json.dumps([{'w':'test','s':0.1,'e':0.5}]))
        (X/'out'/'st_meta.json').write_text(json.dumps({'order':['a','b'],'shots':{'a':[0,30],'b':[30,60]},'zoom':[],'shake':[],'whip':[],'boom':1.0,'demo':[0.5,1]}))
        return
    if fail:
        fail.pop()
        import cv2,glob
        for f in glob.glob('t_frames/f_*.png'):cv2.imwrite(f[:-4]+'.jpg',cv2.imread(f));os.remove(f)
        raise RuntimeError('crash after frames became JPG')
    r=subprocess.run([sys.executable,'tools/cycle.py','t','finish'],capture_output=True,text=True)
    print('\n'.join((r.stdout+r.stderr).strip().splitlines()[-14:]))
    if r.returncode:raise RuntimeError('finish failed, exit %d'%r.returncode)
def render(args,env=None,check=True,cwd=None):
    renders.append(1);d=pathlib.Path(args[4]);sh('ffmpeg','-y','-v','error','-f','lavfi','-i','testsrc2=s=540x960:r=30','-frames:v','60','-start_number','0',str(d/'f_%04d.png'))
j.run_owner=owner;j.run=render
try:j.full_short('ashen','t',{});print('FAIL no crash')
except RuntimeError as e:print('PASS crashed:',e)
try:j.full_short('ashen','t',{});print('FAIL gate failure was ignored')
except RuntimeError as e:print('PASS gate failure blocks:',e)
import json as J;print('PASS not marked done' if 'done' not in J.loads((j.ROOT/'JOB_STATE'/'ashen_t.json').read_text()) else 'FAIL marked done')
print('PASS frames drawn once' if len(renders)==1 else 'FAIL redrawn %d times'%len(renders))
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration','-of','csv=p=0','t_final.mp4'],text=True))
