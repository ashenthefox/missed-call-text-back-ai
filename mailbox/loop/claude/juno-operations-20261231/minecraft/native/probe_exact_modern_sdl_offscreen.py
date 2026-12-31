#!/usr/bin/env python3
'''Test exact official Mojang SDL3 native library's supported offscreen video driver and real software GL pixel readback. No game launch/auth/input or Minecraft scene claims.'''
import os,ctypes as C,ctypes.util,pathlib,zipfile,json,hashlib,time
D=pathlib.Path(__file__).resolve().parent;stage=D/'client_prereqs/26.3-pre-2';j=next(stage.rglob('lwjgl-sdl-3.4.3-natives-linux.jar'));row=next(r for r in json.load(open(D/'NATIVE_CLIENT_PREREQUISITE_STAGE_RECEIPT.json'))['versions']['26.3-pre-2']['rows'] if r.get('path','').endswith(j.name));assert hashlib.file_digest(j.open('rb'),'sha256').hexdigest()==row['sha256'];out=D/'isolated_sdl_offscreen';out.mkdir(exist_ok=True);lib=out/'libSDL3.so';member='linux/x64/org/lwjgl/sdl/libSDL3.so';lib.write_bytes(zipfile.ZipFile(j).read(member));os.environ.update(SDL_VIDEODRIVER='offscreen',LIBGL_ALWAYS_SOFTWARE='1',MESA_SHADER_CACHE_DIR=str(out/'shadercache'))
P=C.c_void_p;I=C.c_int;U=C.c_uint;B=C.c_bool;S=C.c_char_p;F=C.c_float;L=C.c_uint64

def fn(d,n,r,a):f=getattr(d,n);f.restype=r;f.argtypes=a;return f
sdl=C.CDLL(str(lib));gl=C.CDLL(ctypes.util.find_library('GL'));r={'scope':'Exact official 26.3-pre-2 bundled SDL3 native library, supported SDL offscreen video driver, host software GL diagnostic. Actual graphics context/pixel readback, not native Minecraft render, FPS or capture claim. No client launch or auth.','sdl_jar_sha256':row['sha256'],'sdl_so_sha256':hashlib.file_digest(lib.open('rb'),'sha256').hexdigest(),'requested_driver':'offscreen','init_video':False,'window_created':False,'context_created':False,'pixel_readback_pass':False}
err=fn(sdl,'SDL_GetError',S,[]);init=fn(sdl,'SDL_Init',B,[U]);quit=fn(sdl,'SDL_Quit',None,[]);driver=fn(sdl,'SDL_GetCurrentVideoDriver',S,[]);driver_count=fn(sdl,'SDL_GetNumVideoDrivers',I,[]);get_driver=fn(sdl,'SDL_GetVideoDriver',S,[I]);attr=fn(sdl,'SDL_GL_SetAttribute',B,[I,I]);win=fn(sdl,'SDL_CreateWindow',P,[S,I,I,L]);ctx=fn(sdl,'SDL_GL_CreateContext',P,[P]);make=fn(sdl,'SDL_GL_MakeCurrent',B,[P,P]);destroy_ctx=fn(sdl,'SDL_GL_DestroyContext',B,[P]);destroy_win=fn(sdl,'SDL_DestroyWindow',None,[P]);swap=fn(sdl,'SDL_GL_SwapWindow',B,[P]);q=fn(gl,'glGetString',S,[U]);clear_color=fn(gl,'glClearColor',None,[F,F,F,F]);clear=fn(gl,'glClear',None,[U]);read=fn(gl,'glReadPixels',None,[I,I,I,I,U,U,P]);glerr=fn(gl,'glGetError',U,[])
r['available_video_drivers']=[(get_driver(i)or b'').decode()for i in range(driver_count())]
w=None;c=None
try:
 r['init_video']=bool(init(0x20))
 if not r['init_video']:raise RuntimeError((err()or b'').decode())
 r['actual_video_driver']=(driver()or b'').decode();r['attribute_success']={'major':bool(attr(17,4)),'minor':bool(attr(18,5)),'core_profile':bool(attr(21,1))}
 w=win(b'Farlands official SDL graphics diagnostic',64,64,0x2|0x8);r['window_created']=bool(w)
 if not w:raise RuntimeError((err()or b'').decode())
 c=ctx(w);r['context_created']=bool(c)
 if not c or not make(w,c):raise RuntimeError((err()or b'').decode())
 r.update({k:(q(v)or b'').decode()for k,v in [('gl_vendor',0x1F00),('gl_renderer',0x1F01),('gl_version',0x1F02)]})
 rgba=(C.c_ubyte*4)();clear_color(F(.25),F(.50),F(.75),F(1));clear(0x00004000);read(32,32,1,1,0x1908,0x1401,C.cast(rgba,P));r['read_rgba']=list(rgba);r['gl_error']=glerr();r['pixel_readback_pass']=all(abs(a-b)<=2 for a,b in zip(rgba,(64,128,191,255))) and r['gl_error']==0;r['swap_success']=bool(swap(w))
except Exception as e:r['error']=str(e)
finally:
 if c:destroy_ctx(c)
 if w:destroy_win(w)
 quit()
(D/'NATIVE_EXACT_SDL_OFFSCREEN_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
