#!/usr/bin/env python3
'''Compile source-only observer against exact official client jar and exact Fabric 0.20.1 dependencies; no runtime launch/installation.'''
import pathlib,subprocess,json,hashlib,zipfile,shutil,os,re
P=pathlib.Path(__file__).resolve().parent;D=P.parent;J=D/json.loads((D/'JDK25_PORTABLE_RECEIPT.json').read_text())['java'];javac=J.with_name('javac');javap=J.with_name('javap');jar=J.with_name('jar');
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
rows=json.loads((D/'NATIVE_CLIENT_PREREQUISITE_STAGE_RECEIPT.json').read_text())['versions']['26.3-pre-2']['rows'];lib=[]
for r in rows:
 if r['path'].endswith('.jar'):
  p=D/'client_prereqs'/r['path'];assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'] and r['embedded_audio_count']==0;lib.append(p)
for r in json.load(open(D/'NATIVE_CAPTURE_FABRIC_BUILD_DEPENDENCIES_RECEIPT.json'))['rows']:
 p=D/r['path'];assert sha(p)==r['sha256'];lib.append(p)
cp=os.pathsep.join(map(str,lib));classes=P/'classes';classes.mkdir(exist_ok=True);sources=sorted((P/'src').rglob('*.java'));c=subprocess.run([str(javac),'-proc:none','--release','25','-cp',cp,'-d',str(classes),*map(str,sources)],capture_output=True,text=True,timeout=30);assert c.returncode==0,c.stderr
out=P/'juno-farlands-native-observer-0.1.0-source-verified.jar';# Deliberately exclude the self-test from mod artifact.
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)as z:
 for f in sorted(classes.rglob('*.class')):
  if 'SelfTest' not in f.name:z.write(f,str(f.relative_to(classes)))
 for f in sorted((P/'resources').glob('*.json')):z.write(f,f.name)
expected={'juno/farlands/CapturePlan.class','juno/farlands/GameRendererCaptureMixin.class','juno/farlands/NativeRenderObserver.class','fabric.mod.json','juno_farlands_capture.mixins.json'};assert set(zipfile.ZipFile(out).namelist())==expected
# Actual exact target descriptor and native screenshot/public options validated independently with javap.
a=subprocess.run([str(javap),'-s','-cp',cp,'net.minecraft.client.renderer.GameRenderer','net.minecraft.client.Screenshot','net.minecraft.client.Options','net.minecraft.client.renderer.LevelRenderer'],capture_output=True,text=True,timeout=30);assert a.returncode==0
assert re.search(r'public void render\(\);\s+descriptor: \(\)V',a.stdout) and 'takeScreenshot(com.mojang.blaze3d.pipeline.RenderTarget, java.util.function.Consumer<com.mojang.blaze3d.platform.NativeImage>)'in a.stdout and 'getEffectiveRenderDistance();'in a.stdout and 'hasRenderedAllSections();'in a.stdout
compat=subprocess.run([str(javap),'-cp',cp,'org.spongepowered.asm.mixin.MixinEnvironment$CompatibilityLevel'],capture_output=True,text=True,timeout=15);assert 'JAVA_25' in compat.stdout
r=subprocess.run([str(J),'-cp',str(classes)+os.pathsep+cp,'juno.farlands.CapturePlanSelfTest'],capture_output=True,text=True,timeout=20);assert r.returncode==0,r.stderr;assert 'CAPTURE_PLAN_PASS 16 ' in r.stdout,r.stdout
receipt={'scope':'Exact Java25 compile and source plan validation only. Mixin target descriptor/static native method validation. No Fabric/game launch, screenshot, FPS, auth or actual runtime compatibility verified. Source-only staged mod not installed.','official_client_sha256':sha(D/'client_prereqs/26.3-pre-2/client.jar'),'built_jar_sha256':sha(out),'built_jar_bytes':out.stat().st_size,'members':sorted(expected),'sources':{str(p.relative_to(P)):sha(p)for p in sources},'plan_self_test_output':r.stdout.strip(),'target_descriptor_check':True,'mixin_java25_constant_exists':True,'runtime_tested':False,'actual_native_capture':False,'release_authorized':False};(P/'NATIVE_CAPTURE_OBSERVER_BUILD_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k not in ('sources','members')},indent=2))
