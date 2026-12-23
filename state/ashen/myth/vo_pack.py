# recordings -> game sounds, packed as resources.zip inside the world, so they load with it
import json,os,subprocess,zipfile,math,sys,shutil
V='/home/claude/myth/vo'; os.makedirs(V+'/ogg',exist_ok=True); L=json.load(open(V+'/lines.json')); J=json.load(open(V+'/log.json')); D={}
FXS={'Nobody':"asetrate=24000*0.94,aresample=24000,atempo=1.04,equalizer=f=160:t=q:w=1:g=4,aecho=0.85:0.5:28|55:0.28|0.16",'KingVarro':"equalizer=f=140:t=q:w=1:g=3,aecho=0.9:0.4:35:0.12",'far':"highpass=f=250,lowpass=f=3200,aecho=0.8:0.6:90|170|260:0.4|0.25|0.14"}
pad=lambda n:.0
for i,(n,t) in L.items():
    if i not in J: continue
    fx=[]; 
    if n=='Nobody!': fx=[FXS['Nobody'],FXS['far']]
    elif n.endswith('!'): fx=[FXS['far']]
    elif n in FXS: fx=[FXS[n]]
    o=f'{V}/ogg/{i}.ogg'; src=f'{V}/raw/{i}.wav'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(src) or '-f' in sys.argv:
        af=','.join(fx+['silenceremove=start_periods=1:start_threshold=-50dB','loudnorm=I=-15:TP=-1.5:LRA=9','aresample=44100'])
        subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af',af,'-ac','1','-ar','44100','-c:a','libvorbis','-q:a','5',o],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',o],capture_output=True,text=True).stdout); tail=.35 if n.rstrip('!')=='Nobody' or n.endswith('!') else 0
    D[i]=math.ceil((d-tail)*20)
json.dump(D,open(V+'/dur.json','w'))
S={f'v.{i}':{"category":"voice","sounds":[{"name":f"myth:v/{i}","attenuation_distance":48}]} for i in D}
Z=V+'/resources.zip'; z=zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED)
z.writestr('pack.mcmeta',json.dumps({"pack":{"description":"MYTH voices","min_format":[int(a) for a in sys.argv[1].split('.')] if len(sys.argv)>1 and sys.argv[1][0].isdigit() else [75,0],"max_format":[75,0] if not(len(sys.argv)>1 and sys.argv[1][0].isdigit()) else [int(a) for a in sys.argv[1].split('.')],"pack_format":75}}))
z.writestr('assets/myth/sounds.json',json.dumps(S))
for i in D: z.write(f'{V}/ogg/{i}.ogg',f'assets/myth/sounds/v/{i}.ogg')
z.close(); print(len(D),'of',len(L),'voices',round(os.path.getsize(Z)/1e6,1),'MB',round(sum(D.values())/20),'s')
