"""Read-only checks against V9 and V10."""
import importlib.util,sys
from pathlib import Path
for k,path in enumerate([Path(sys.argv[1]),Path(__file__).with_name('JUNO_V10.py')]):
    spec=importlib.util.spec_from_file_location('j',path);j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
    print(path.name,j.sha(path))
    for cmd in ['new shoebilly test','shoebilly stills test','ashen stills test','ashen template test','minecraft film-job test','minecraft cut-job test']:
        try:j.parse_command(cmd);allowed=True
        except ValueError:allowed=False
        print(cmd,allowed);assert allowed==bool(k)
    for name in ['lane_env','require_review','fox_run','register_local','final_sheet']:
        print(name, hasattr(j,name));assert hasattr(j,name)==bool(k)
    if sys.platform!='win32':
        try:j.p0_matrix()
        except RuntimeError as e:print('BLOCKED',e)
        else:raise AssertionError('Unexpected Windows claim')
