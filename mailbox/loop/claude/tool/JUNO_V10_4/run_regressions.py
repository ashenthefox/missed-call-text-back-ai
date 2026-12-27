"""Run the entire portable controller suite with newly generated test media.
The native Windows engine and real channel productions require separate P0/P1 tests.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
TESTS = ROOT / "tests"
CONTROLLER = ROOT / "JUNO_V10_4.py"

def run(title, *args, cwd=ROOT):
    print("\n=== " + title + " ===", flush=True)
    subprocess.run([sys.executable, *map(str,args)],cwd=cwd,check=True,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})

def main():
    run("verify or assemble exact local controller",ROOT/"build_local.py")
    for filename in ("test_build_local.py","test_bootstrap_retry.py","test_venv_version.py","test_hardening.py","test_lifecycle_hardening.py","test_queue_journal.py","test_crash_and_meter.py","test_recovery.py","test_faults.py"):
        run(filename,TESTS/filename)
    for filename in ("test_upstream_p0.py","test_disk.py","test_upstream_fuzz.py"):
        run(filename,TESTS/filename,CONTROLLER)
    run("dashboard authorization",TESTS/"test_dashboard_security.py")
    if os.name != "nt":
        run("actual SIGINT shutdown with simulated owner",TESTS/"test_graceful_shutdown.py")
    with tempfile.TemporaryDirectory(prefix="Juno QA é ") as temporary:
        fixtures=Path(temporary)/"test fixtures"
        run("generate fresh synthetic test fixtures",TESTS/"make_fixtures.py",fixtures)
        run("media timeline",TESTS/"test_media.py",fixtures,TESTS/"reference_gate60.py")
        run("real FFmpeg preflight",TESTS/"test_real_preflight.py",fixtures)
        run("four final QA formats",TESTS/"test_final_sheets.py",fixtures)
    for filename in ("test_upstream_sim_setup.py","test_upstream_dashboard_load.py"):
        run(filename,TESTS/filename,CONTROLLER,cwd=TESTS)
    print("\nPASS portable regression suite; native Windows P0 and production P1 remain separate.",flush=True)

if __name__=="__main__":
    main()
