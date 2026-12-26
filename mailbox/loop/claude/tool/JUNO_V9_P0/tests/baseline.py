import sys,os,importlib.util,pathlib,tempfile,shutil,types,json,subprocess,signal,contextlib,io
tool=pathlib.Path(sys.argv[1]).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):exec((tool/'boot_common.py').read_text())
j.detect_devices=lambda:{}
old=j.run
def fault(a,*args,**kw):
    if 'readiness' in a and a[-1] in ('shoebilly','ashen'):
        return subprocess.CompletedProcess(a,1,'MISSING 20 GiB free where the work goes\nREADINESS PREFLIGHT: FAIL')
    return old(a,*args,**kw)
j.run=fault
s={'ready':False}
with contextlib.redirect_stdout(io.StringIO()):j.command_execute(('bootstrap',),s)
print('Injected failure in both Shorts readiness calls. dashboard ready =',s['ready'])
print('lane map:',s.get('lanes'))
j.shutil.disk_usage=lambda p:types.SimpleNamespace(free=int(19.6*(1<<30)))
j.mem_status=lambda:{}
try:j.check_storage('ashen');blocked=False
except RuntimeError:blocked=True
print('Simulated 19.6 GiB blocked by job launch guard:',blocked)
p=j.ROOT/'SETUP_PROVEN.json'
print('Proof stamped with missing evidence:',p.exists())
assert not s['ready'] and blocked and not p.exists()
