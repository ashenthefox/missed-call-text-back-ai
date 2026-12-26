import importlib.util,os,sys,tempfile,zipfile,shutil,statistics,time,hashlib,io,contextlib,json,subprocess,types
from pathlib import Path
root=Path.cwd()
def load(p):
    s=importlib.util.spec_from_file_location('j',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    m.MASTER=root/'owner/MASTER';m.W=root/'LAB thử 01';m.X=m.W/'shorts'/'shorts_export'
    return m
a=load('main/mailbox/loop/claude/tool/JUNO_V8.py');b=load('build/JUNO_V9.py')
print('Linux, verified subset, no Windows endpoints')
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)
    with zipfile.ZipFile('subset.zip') as z:
        print('Manifest',b.repair_manifest(z,p),b.sha(p/'MASTER_LIST.csv'));print('Repeat',b.repair_manifest(z,p))
        (p/'MASTER_LIST.csv').write_text('unexpected')
        try:b.repair_manifest(z,p);raise AssertionError('unexpected overwrite')
        except RuntimeError:assert (p/'MASTER_LIST.csv').read_text()=='unexpected';print('Conflicting file preserved')
cmp=b.compare_sources();print('reference match count',sum(r['equal'] for r in cmp.values()),'of',len(cmp))
Path('proof/reference-comparison.json').write_text(json.dumps(cmp,indent=1))
for lane in b.LANES:
    names=b.get_gate_lists()[lane]
    missing=[n for n in names if not (b.MASTER/n).is_file()]
    print(lane,'required files',len(names),'not in subset',len(missing))
names=[n for n in b.get_gate_lists()['ashen'] if (b.MASTER/n).is_file()]
vals=[]
for j in (a,b):
    j.get_gate_lists=lambda:{'ashen':names}
    times=[]
    for n in range(5):
        start=time.perf_counter();rows=j.still_open('ashen');times.append(round(1000*(time.perf_counter()-start),2))
    print(j.__file__.split('/')[-1],'ms for',len(rows),'existing gate docs, 5 trials',times,'median',statistics.median(times));vals.append(rows)
assert vals[0]==vals[1];print('Document hashes and unfinished flags identical. No reads ticked.')
print('Java 21',b.resolve_java(dict(os.environ)))
from PIL import Image
x,y=(Image.open(root/k/'s_0030.png').convert('RGBA') for k in ('GOOD','CORRECTED'))
assert x.size==y.size and x.tobytes()==y.tobytes()
print('RGBA match',x.size,'SHA256 of decoded bytes',hashlib.sha256(x.tobytes()).hexdigest())
print('Controller proof key with Linux interpreters (test fixture only)')
runtime={k:root/f/'bin/python' for k,f in [('render','v313'),('tts','voice'),('edit','edit')]}
assert b.proof_key(runtime,os.environ)
print('Complete engine attestation paths available.')
