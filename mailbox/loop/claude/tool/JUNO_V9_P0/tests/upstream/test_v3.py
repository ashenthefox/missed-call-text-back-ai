import importlib.util,os,sys,json,pathlib,stat,tempfile
spec=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(spec);spec.loader.exec_module(j)
d=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();j.LOG=d/'log';j.ROOT=d;j.X=d;ok=lambda c,w:print('PASS' if c else 'FAIL',w) or c or sys.exit(1)
e=d/'bin';e.mkdir();f=e/'onlychild';f.write_text('#!/bin/sh\necho hi\n');f.chmod(0o755)
ok(j.run(['onlychild'],env={'PATH':str(e.resolve())}).stdout=='hi\n','program found on child PATH')
P=j.parse_command
ok(P('edit fix a')==('edit','fix','a'),'edit fix');ok(P('edit go a --song "x y.opus" --chorus 11')[-1]=='11','edit flags')
for bad in ('edit go a --song ../x','edit go a --cmd x','edit go a; del'):
    try:P(bad);ok(False,bad)
    except Exception:ok(True,'refused '+bad)
# resume: fail during render, then run the same command again
calls=[];boom=[True]
j.require_read=lambda l:None;j.verify_pair=lambda n:None;j.check_storage=lambda l:None;j.source_hashes=lambda n:{'h':1};j.RENDER='r'
png=b'\x89PNG\r\n\x1a\n'+b'0'*20+b'IEND\xae\x42\x60\x82'
def owner(a,env,*k,**kw):
    calls.append(a[-1])
    if a[-1]=='all-pre':(d/'s_vo').mkdir();(d/'out').mkdir(exist_ok=True);(d/'out'/'ss_meta.json').write_text(json.dumps({'shots':{'a':[0,3]}}))
    else:(d/'s_final.mp4').write_bytes(b'mp4')
def render(args,env=None,check=True,cwd=None):
    fr=d/'s_frames';(fr/'f_0000.png').write_bytes(png)
    if boom[0]:(fr/'f_0001.png').write_bytes(b'\x89PNG cut');raise RuntimeError('crash')
    for i in (1,2):
        p=fr/f'f_{i:04}.png'
        if not p.exists():p.write_bytes(png)
j.run_owner=owner;j.run=render
try:j.full_short('ashen','s',{})
except RuntimeError:ok(True,'first run crashes')
boom[0]=False;j.full_short('ashen','s',{});ok(calls==['all-pre','finish'],'voice not redone after crash')
ok(len(list((d/'s_frames').glob('*.old-*')))==1,'broken frame set aside and redrawn')
n=len(calls);j.full_short('ashen','s',{});ok(len(calls)==n,'finished job not remade')
import shutil;shutil.rmtree(d)
