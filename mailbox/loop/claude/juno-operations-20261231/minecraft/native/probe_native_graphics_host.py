#!/usr/bin/env python3
'''Graphics capability diagnostic, not a Minecraft launch or rendered Farlands evidence.'''
import ctypes as C,ctypes.util,os,json,pathlib,shutil,glob
D=pathlib.Path(__file__).resolve().parent
os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
P=C.c_void_p;I=C.c_int;U=C.c_uint
report={'scope':'Isolated Mesa EGL surfaceless OpenGL capability test. No Minecraft client, game launch, frame timing or real visible display; renderer capacity only.','display_present':bool(os.environ.get('DISPLAY')),'wayland_present':bool(os.environ.get('WAYLAND_DISPLAY')),'launcher_executable_present':{x:bool(shutil.which(x))for x in ['minecraft-launcher','prismlauncher','MultiMC']},'standard_minecraft_install_dir_present':(pathlib.Path.home()/'.minecraft').is_dir(),'graphics_tools':{x:bool(shutil.which(x))for x in ['Xvfb','Xorg','ffmpeg','ffprobe']},'dri_node_present':bool(glob.glob('/dev/dri/*')),'xorg_dummy_driver_present':bool(glob.glob('/usr/lib/xorg/modules/drivers/dummy_drv.so')),'vulkan_loader_library':ctypes.util.find_library('vulkan'),'egl_library':ctypes.util.find_library('EGL'),'gl_library':ctypes.util.find_library('GL')}
def fn(lib,name,ret,args):
 f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
if report['egl_library'] and report['gl_library']:
 egl=C.CDLL(report['egl_library']);gl=C.CDLL(report['gl_library']);error=fn(egl,'eglGetError',U,[]);display_fn=fn(egl,'eglGetPlatformDisplay',P,[U,P,P]);init=fn(egl,'eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)]);bind=fn(egl,'eglBindAPI',U,[U]);choose=fn(egl,'eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)]);surface_fn=fn(egl,'eglCreatePbufferSurface',P,[P,P,C.POINTER(I)]);context_fn=fn(egl,'eglCreateContext',P,[P,P,P,C.POINTER(I)]);make=fn(egl,'eglMakeCurrent',U,[P,P,P,P]);q=fn(gl,'glGetString',C.c_char_p,[U]);term=fn(egl,'eglTerminate',U,[P]);destroy_context=fn(egl,'eglDestroyContext',U,[P,P]);destroy_surface=fn(egl,'eglDestroySurface',U,[P,P]);
 d=display_fn(0x31DD,None,None);ma=I();mi=I();report['egl_platform_display_handle_created']=bool(d)
 if d and init(d,C.byref(ma),C.byref(mi)):
  report['egl_version']=f'{ma.value}.{mi.value}';report['egl_bound_desktop_gl']=bool(bind(0x30A2));attrs=(I*13)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038);cfg=P();num=I();
  if choose(d,attrs,C.byref(cfg),1,C.byref(num)) and num.value:
   pb=(I*5)(0x3057,64,0x3056,64,0x3038);surf=surface_fn(d,cfg,pb);report['egl_64px_pbuffer_created']=bool(surf);contexts=[]
   for major,minor,profile in [(4,5,1),(3,3,1),(2,1,0)]:
    arr=[0x3098,major,0x30FB,minor]+([0x30FD,profile] if profile else [])+[0x3038];a=(I*len(arr))(*arr);ctx=context_fn(d,cfg,None,a);row={'requested_major':major,'requested_minor':minor,'core_profile_requested':bool(profile),'created':bool(ctx)}
    if ctx and surf and make(d,surf,surf,ctx):
     row.update({key:(q(value) or b'').decode(errors='replace') for key,value in [('gl_vendor',0x1F00),('gl_renderer',0x1F01),('gl_version',0x1F02),('glsl_version',0x8B8C)]});make(d,None,None,None)
    elif ctx:row['error']=hex(error())
    if ctx:destroy_context(d,ctx)
    contexts.append(row)
   report['egl_contexts']=contexts
   if surf:destroy_surface(d,surf)
  else:report['egl_config_error']=hex(error())
  term(d)
 else:report['egl_init_error']=hex(error())
(D/'NATIVE_GRAPHICS_HOST_DIAGNOSTIC_RECEIPT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
