"""Run portable regression fixtures on Linux from a fresh temporary folder."""
import tempfile,shutil,subprocess,sys,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp)
    for p in (root/'tests').glob('*.py'):shutil.copy2(p,d)
    for p in (root/'tests/upstream').glob('*.py'):shutil.copy2(p,d)
    for n in ('JUNO_V9.py','START_JUNO.cmd'):shutil.copy2(root/n,d)
    for f in ('p0_tests','baseline','coordinator','matrix_sim','test_v2','test_v3','test_v4','test_v5','test_v9_simulated_setup'):
        r=subprocess.run([sys.executable,f+'.py',str(d/'JUNO_V9.py')],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print(f,r.returncode,r.stdout.strip().splitlines()[-1],flush=True)
        if r.returncode or ('FAILURES ' in r.stdout and 'FAILURES 0' not in r.stdout):raise SystemExit(r.stdout)
