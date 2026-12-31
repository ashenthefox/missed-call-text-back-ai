import json,pathlib,os,subprocess
root=pathlib.Path(__file__).resolve().parent
base=root.parent/'audit/recovery_archives/ASHEN_MC_RECOVERY_MINIMAL_SOURCE_QA.zip/mc_recovery_selected/official_runtime'
d=json.loads((base/'run.json').read_text());cp=[str(root/'mc'/p.split('/mc/',1)[1]) for p in d['cp']]
missing=[p for p in cp if not pathlib.Path(p).is_file()];assert not missing,missing
game=root/'rig/game'
skin=game/'resourcepacks/ashen_skin_pack.zip'
if skin.exists():skin.rename(game/'resourcepacks/ashen.zip')
env=os.environ.copy();env.pop('JAVA_TOOL_OPTIONS',None);env.pop('_JAVA_OPTIONS',None)
env.update(LIBGL_ALWAYS_SOFTWARE='1',GALLIUM_DRIVER='llvmpipe',MESA_GL_VERSION_OVERRIDE='4.5',LP_NUM_THREADS='4',ALSOFT_DRIVERS='null')
cmd=['java','-Dorg.lwjgl.glfw.libname='+str(root/'noscreen/libglfw_noscreen.so'),'-Xms512m','-Xmx3072m','-XX:ActiveProcessorCount=4','-XX:+UseG1GC','-cp',os.pathsep.join(cp),d['main'],'--username','AshenTheFox','--version','1.21.11','--gameDir',str(game),'--assetsDir',str(root/'mc/assets'),'--assetIndex',str(d['ai']),'--width','960','--height','540','--quickPlaySingleplayer','Kingsfall SMP']
print('Launching original client',flush=True)
subprocess.run(cmd,cwd=game,env=env,check=True)
