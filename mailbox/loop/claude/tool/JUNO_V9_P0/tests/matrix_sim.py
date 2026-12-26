"""Test mocks from the earlier project, with explicit pass lines and controlled cache proof."""
import sys,os,time,tempfile,shutil,types,pathlib,importlib.util,subprocess,json,contextlib,io
tool=pathlib.Path(sys.argv[1]).resolve().parent
exec((tool/'boot_common.py').read_text())
orig=j.run;calls=[];mode=['ok']
def run(a,*args,**kw):
    t=' '.join(map(str,a))
    if 'readiness' in a:
        if mode[0]=='disk' and a[-1] in ('ashen','shoebilly'):return subprocess.CompletedProcess(a,1,'MISSING 20 GiB\nREADINESS PREFLIGHT: FAIL')
        return subprocess.CompletedProcess(a,0,'READINESS PREFLIGHT: PASS (not production acceptance)')
    if 'selftest.py' in t or 'acceptance.py' in t:calls.append(t)
    if mode[0]=='offline' and 'isolated_voice_weights' in t:raise OSError('offline')
    return orig(a,*args,**kw)
j.run=run;j.log=lambda *a:None;j.detect_devices=lambda:{};j.proof_key=lambda *a:'key'
j.evidence=lambda key:{'fingerprint':key} if key and len(calls)>=3 else None
try:
    for n in (1,2,3,4):
        if n==3:
            j.ROOT=T/'clean';j.W=j.ROOT/'CW';j.MASTER=j.ROOT/'MASTER';j.X=j.W/'shorts'/'shorts_export';j.TOOLS=j.ROOT/'_bootstrap'
            calls.clear()
        s={'ready':False}
        j.command_execute(('bootstrap',),s)
        print(n,'simulated','existing' if n<=2 else 'clean','ready',s['ready'],'cached',j.LAST_SETUP['used_cache'],'slow probes cumulative',len(calls))
        assert s['ready'] and j.LAST_SETUP['used_cache']==(n%2==0) and len(calls)==3
    for problem in ('disk','offline'):
        mode[0]=problem;s={'ready':False};j.command_execute(('bootstrap',),s)
        print('Injected',problem,'ready lanes',[k for k,v in s['lanes'].items() if v['ready']])
        assert not s['ready'] and {k for k,v in s['lanes'].items() if v['ready']}=={'edit','minecraft'}
finally:shutil.rmtree(T)
