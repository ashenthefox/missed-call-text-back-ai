#!/usr/bin/env python3
'''Test isolated unprivileged Xorg dummy display, no system changes and no game. Never disables display access control.'''
import pathlib,tempfile,os,subprocess,time,json,secrets,shutil
D=pathlib.Path(__file__).resolve().parent;out=D/'isolated_dummy_display';out.mkdir(exist_ok=True)
conf=out/'xorg-dummy.conf';conf.write_text('''Section "ServerFlags"
 Option "AutoAddDevices" "false"
 Option "AutoEnableDevices" "false"
 Option "AllowMouseOpenFail" "true"
EndSection
Section "Device"
 Identifier "DummyDevice"
 Driver "dummy"
 VideoRam 128000
EndSection
Section "Monitor"
 Identifier "DummyMonitor"
 HorizSync 5.0-1000.0
 VertRefresh 5.0-200.0
 Modeline "1920x1080" 148.50 1920 2008 2052 2200 1080 1084 1089 1125 +HSync +VSync
EndSection
Section "Screen"
 Identifier "DummyScreen"
 Device "DummyDevice"
 Monitor "DummyMonitor"
 DefaultDepth 24
 SubSection "Display"
  Depth 24
  Modes "1920x1080"
 EndSubSection
EndSection
''');r={'scope':'Unprivileged isolated Xorg dummy graphics/capture infrastructure diagnostic only; no Minecraft, no authentication bypass, no actual game footage.','display_created':False,'x11_capture_available':False}
if not all(shutil.which(k) for k in ('Xorg','xauth','xdpyinfo','ffmpeg')):
 r['reason']='required host tools unavailable'
else:
 num=next((n for n in range(90,100)if not pathlib.Path(f'/tmp/.X{n}-lock').exists() and not pathlib.Path(f'/tmp/.X11-unix/X{n}').exists()),None)
 if num is None:r['reason']='no isolated display number available'
 else:
  display=f':{num}';af=out/'probe.xauth';af.touch(mode=0o600,exist_ok=True);os.chmod(af,0o600);cookie=secrets.token_hex(16); auth=subprocess.run(['xauth','-f',str(af)],input=f'add {display} MIT-MAGIC-COOKIE-1 {cookie}\n',text=True,capture_output=True);env={**os.environ,'DISPLAY':display,'XAUTHORITY':str(af),'LIBGL_ALWAYS_SOFTWARE':'1','MESA_SHADER_CACHE_DIR':str(out/'shadercache')};
  if auth.returncode:r['reason']='private local display auth preparation failed'
  else:
   p=None
   try:
    with (out/'xorg-startup.log').open('w') as log:
     p=subprocess.Popen(['Xorg',display,'-config',str(conf),'-logfile',str(out/'xorg-server.log'),'-auth',str(af),'-nolisten','tcp','-noreset','-novtswitch','-sharevts'],env=env,cwd=out,stdout=log,stderr=subprocess.STDOUT)
     for i in range(20):
      if p.poll() is not None:break
      q=subprocess.run(['xdpyinfo','-display',display],env=env,capture_output=True,text=True,timeout=3)
      if q.returncode==0:
       r['display_created']=True;r['display_number']=display;r['xdpyinfo_dimensions_lines']=[ln.strip() for ln in q.stdout.splitlines() if 'dimensions:' in ln];break
      time.sleep(.25)
     if r['display_created']:
      v=subprocess.run(['ffmpeg','-v','error','-nostdin','-f','x11grab','-framerate','1','-video_size','1920x1080','-i',display,'-frames:v','1','-f','null','-'],env=env,capture_output=True,text=True,timeout=10);r['x11_capture_available']=v.returncode==0;r['x11_capture_error']=v.stderr[-1000:]
     else:r['reason']='isolated Xorg could not become available using standard unprivileged route';r['process_exit']=p.poll()
   except Exception as e:r['reason']=str(e)
   finally:
    if p is not None and p.poll() is None:
     p.terminate()
     try:p.wait(timeout=5)
     except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
    af.unlink(missing_ok=True)
    if (out/'xorg-startup.log').exists():r['startup_tail']=(out/'xorg-startup.log').read_text(errors='replace')[-1500:]
(D/'NATIVE_ISOLATED_XORG_DIAGNOSTIC_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
