# package the map: clean world folder + skins, level.dat set for a cheats-on singleplayer world
import sys,shutil,os,glob,subprocess
sys.path.insert(0,'/home/claude/myth/src')
import nbtlib
S='/home/claude/myth/final_world'; O='/home/claude/myth/out/MYTH Map Pack'; W=O+'/1 - put in saves/Kingsfall SMP'
shutil.rmtree(O,ignore_errors=True); shutil.copytree(S,W)
for p in ('playerdata','stats','advancements','session.lock','level.dat_old'):
    q=f'{W}/{p}'; shutil.rmtree(q) if os.path.isdir(q) else os.path.exists(q) and os.remove(q)
f=nbtlib.load(W+'/level.dat'); d=f['Data'] if 'Data' in f else f['']['Data']
print({k:(v if not isinstance(v,(dict,list)) else '...') for k,v in d.items()})
d['LevelName']=nbtlib.String('Kingsfall SMP'); d['allowCommands']=nbtlib.Byte(1); d['GameType']=nbtlib.Int(0); d.pop('Player',None)
f.save(W+'/level.dat')
K='/home/claude/myth/kit_out'; shutil.copytree(K,O+'/2 - put in .minecraft')

shutil.copy('/home/claude/myth/vo/resources.zip',W+'/resources.zip')
shutil.copy('/home/claude/myth/src/readme.txt',O+'/READ ME FIRST.txt')
