"""Deterministic SIGKILL sweep of upstream simulated setup and render workers."""
import sys,pathlib,tempfile,subprocess,concurrent.futures,signal
tool=pathlib.Path(sys.argv[1]).resolve()
tests=pathlib.Path(sys.argv[2]).resolve()
def trial(arg):
    kind,n=arg
    with tempfile.TemporaryDirectory(prefix='juno-qa-') as d:
        def go(k):
            return subprocess.run([sys.executable,'-I',tests/('test_kill_'+kind+'_worker.py'),tool,d,str(k)],capture_output=True,text=True,timeout=60)
        a=go(n)
        if a.returncode==0:return 'after last tick'
        if a.returncode!=-signal.SIGKILL:return 'first error '+a.stderr[-120:]
        b=go(0)
        if b.returncode!=0:return 'resume error '+b.stderr[-120:]
        return 'terminated then recovered'
import collections
for kind,limit in [('setup',160),('render',64)]:
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        seq=list(pool.map(trial,[(kind,n) for n in range(1,limit+1)]))
        print(kind,len(seq),dict(collections.Counter(seq)),flush=True)
        for idx,r in enumerate(seq):
            if 'error' in r:print(kind,idx+1,r)
