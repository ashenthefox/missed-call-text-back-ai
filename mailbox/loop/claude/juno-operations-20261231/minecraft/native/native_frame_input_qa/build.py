#!/usr/bin/env python3
"""Source-only staging. No native client launch, account, mod installation, or gameplay."""
import pathlib,subprocess,json,hashlib,zipfile,os,re
P=pathlib.Path(__file__).resolve().parent;D=P.parent;J=D/json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text())['java'];javac=J.with_name('javac');javap=J.with_name('javap')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
lib=[]
for r in json.loads((D/'NATIVE_CLIENT_PREREQUISITE_STAGE_RECEIPT.json').read_text())['versions']['26.3-pre-2']['rows']:
 if r['path'].endswith('.jar'):
  p=D/'client_prereqs'/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'] and r['embedded_audio_count']==0;lib.append(p)
for r in json.load(open(D/'NATIVE_CAPTURE_FABRIC_BUILD_DEPENDENCIES_RECEIPT.json'))['rows']:
 p=D/r['path'];assert sha(p)==r['sha256'];lib.append(p)
cp=os.pathsep.join(map(str,lib));classes=P/'classes';classes.mkdir(exist_ok=True);sources=sorted((P/'src').rglob('*.java'))
r=subprocess.run([str(javac),'-proc:none','--release','25','-cp',cp,'-d',str(classes),*map(str,sources)],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stderr
s=subprocess.run([str(javap),'-p','-c','-cp',cp,'net.minecraft.client.MouseHandler','net.minecraft.client.Minecraft','net.minecraft.client.Options','net.minecraft.client.Camera'],capture_output=True,text=True,timeout=60);assert s.returncode==0,s.stderr
a=s.stdout;mouse=a.split('public void onMove(long, double, double, double, double);',1)[1].split('public ',1)[0];present=a.split('public void renderFrame(boolean);',1)[1].split('public ',1)[0];assert 'Field mouseGrabbed:Z' in mouse and 'isWindowActive:()Z' in mouse and len(re.findall(r'putfield .*Field accumulatedDY:D',mouse))==2
assert len(re.findall(r'InterfaceMethod com/mojang/renderpearl/api/device/GpuSurface.present:\(\)V',present))==1
assert present.index('GameRenderer.render:()V')<present.index('CommandEncoder.submit:()V')<present.index('GpuSurface.present:()V')
range_code=a.split('String options.renderDistance',1)[1].split('Field renderDistance:',1)[0];assert re.search(r'iconst_2[\s\S]*?bipush\s+32[\s\S]*?bipush\s+16[\s\S]*?bipush\s+12',range_code)
assert 'long 1000000000l' in a and 'public float getFov();' in a
out=P/'native-frame-input-qa-0.1.0-compiled-not-runtime-tested.jar'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(classes.rglob('*.class')):z.write(f,str(f.relative_to(classes)))
 for f in sorted((P/'resources').glob('*.json')):z.write(f,f.name)
receipt={'scope':'Verified exact official client source/disassembly and compiled observer only; no launch, actual native input, presentation, FPS, capture, photon or remote latency measured.','exact_client_sha256':sha(D/'client_prereqs/26.3-pre-2/client.jar'),'jar_sha256':sha(out),'sources':{str(f.relative_to(P)):sha(f) for f in sources},'checks':['native onMove active-window grabbed branch first accumulatedDY PUTFIELD; x/y absolute not recorded','renderFrame invokes exactly one native GpuSurface.present after GameRenderer.render and submit','Options range 2..32 (heap>=1e9 bytes), else2..16; default12','actual Camera.getFov public'], 'actual_native_run':False,'auth_bypass':False}
(P/'BUILD_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
