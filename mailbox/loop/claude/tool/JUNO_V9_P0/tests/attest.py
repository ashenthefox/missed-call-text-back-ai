"""Linux acceptance of real cache evidence. Does not set the live approval stamp."""
from pathlib import Path
import sys,importlib.util,os,shutil,json
tool=Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location('j',tool);j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
root=Path.cwd();j.MASTER=root/'owner/MASTER';j.ROOT=root/'voice_lab';j.TOOLS=root/'build/res';j.X=root/'LAB thử 01/shorts/shorts_export'
runtime={k:root/d/'bin/python' for k,d in (('tts','voice'),('render','v313'),('edit','edit'))}
key=j.proof_key(runtime,os.environ)
assert key
p=j.ROOT/'_checks'/'V9_SELFTEST.log'
shutil.copyfile('proof/final_render.log',p)
real=j.evidence(key);assert real
print('Linux only. Real render log, Whisper model hashes, WAV and transcript accepted.',real)
assert real==j.evidence(key)
with p.open('a') as f:f.write('\nchanged')
assert real!=j.evidence(key)
shutil.copyfile('proof/final_render.log',p)
print('Changed render receipt invalidates proof. Repeat read stable.',real==j.evidence(key))
