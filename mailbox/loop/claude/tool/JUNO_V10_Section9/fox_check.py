from pathlib import Path
import JUNO_V10 as j
import os,sys,shutil,tempfile,shlex
proof=Path(__file__).parent/'proof'
with tempfile.TemporaryDirectory(prefix='Juno thử ') as td:
    j.JUNO=Path(td);j.ROOT=j.JUNO/'root';j.LOG=j.ROOT/'log';j.X=j.ROOT/'shorts_export';(j.X/'mc').mkdir(parents=True)
    src=Path(sys.argv[1]).absolute();kit=j.X.parent/'fox_kit';shutil.copytree(src,kit)
    for p in kit.glob('*.py'):
        p.write_text(p.read_text().replace(src.parent.as_posix(),kit.parent.as_posix()))
    j.RENDER=Path(sys.executable)
    if os.name!='nt':
        j.RENDER=j.JUNO/'py'
        j.RENDER.write_text('#!/bin/sh\nexec '+shlex.quote(sys.executable)+' "$@"\n');j.RENDER.chmod(0o700)
    d=j.create_job('ashen','testfox');j.fox_template('testfox')
    p=d/'source/scene.py';env=j.fox_env('testfox',dict(os.environ))
    j.run([j.RENDER,'-I',p,'plan'],env);j.fox_run('testfox',env,True)
    p.write_text('\n'.join('CUTS = [("S1",0.)]' if x.startswith('CUTS =') else x.replace('END_T = 22.20','END_T = 0.034') for x in p.read_text().splitlines()))
    j.register_local('ashen','testfox',j.script_id('ashen','testfox'));j.spec('ashen','testfox')
    j.run([j.RENDER,'-I',p,'plan'],env)
    try:
        j.fox_run('testfox',env)
        j.check_fox(d/'frames',d/'plan.json')
        f=d/'frames/f_0001.jpg';t=f.stat().st_mtime_ns
        j.fox_run('testfox',env);assert t==f.stat().st_mtime_ns
        shutil.copyfile(f,proof/'fox-native.jpg')
        print('PASS 720x1280 native animation frame + resume')
    finally:
        for f in d.glob('frames*.log'):print(f.read_text()[-1800:])
