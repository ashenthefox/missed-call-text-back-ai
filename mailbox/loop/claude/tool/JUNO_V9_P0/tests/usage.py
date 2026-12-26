"""Measure an isolated real encoder run on a synthetic fixture. Does not measure a production job."""
from pathlib import Path
import subprocess,time,importlib.util,sys,os,shutil,tempfile,json
base=Path.cwd()
t=base/'main/mailbox/loop/claude/tool'
tool=base/'build/JUNO_V9.py'
spec=importlib.util.spec_from_file_location('j',tool)
j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
d=Path(tempfile.mkdtemp(prefix='meter-',dir=base));j.ROOT=d
for name in ('mc','scripts','tools','assets','fonts'):
    shutil.copytree(base/'LAB thử 01/shorts/shorts_export'/name,d/name)
temp=d/'temp';temp.mkdir()
def footprint():
    files=[p.stat() for p in d.rglob('*') if p.is_file()]
    return sum(s.st_size for s in files),sum(s.st_blocks*512 for s in files)
first=footprint();peak=list(first)
with j.Meter('2s synthetic media, real cycle finish and gate') as m:
    with (d/'run.log').open('wb') as out:
        proc=subprocess.Popen([base/'v313/bin/python',t/'test_v3_real_finisher.py',tool],env={**os.environ,'TMPDIR':str(temp)},cwd=d,stdout=out,stderr=subprocess.STDOUT)
        while proc.poll() is None:
            try:peak=list(map(max,peak,footprint()))
            except FileNotFoundError:pass
            time.sleep(.25)
last=footprint()
assert proc.returncode==0
text=(d/'run.log').read_text()
assert 'PASS gate failure blocks' in text and 'PASS frames drawn once' in text
row={'description':'Synthetic, 60 540x960 frames converted to JPG, FFmpeg H.264 + AAC and intentional rejection by the real quality gate. Other concurrent downloads affect the whole-volume meter. Use only directory deltas for this fixture.','observations':m.row,'sample_period_seconds':.25,'fixture_peak_logical_delta_bytes':peak[0]-first[0],'fixture_peak_allocated_delta_bytes':peak[1]-first[1],'fixture_end_allocated_delta_bytes':last[1]-first[1],'file_bytes':(d/'t_final.mp4').stat().st_size,'sha256':j.sha(d/'t_final.mp4')}
(base/'proof/synthetic-storage.json').write_text(json.dumps(row,indent=2))
print(row)
