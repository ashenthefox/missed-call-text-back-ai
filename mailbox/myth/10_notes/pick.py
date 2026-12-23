import json,urllib.request,hashlib,time,os,shutil
K=json.load(open('/home/claude/skins/keep.json'))
P=dict(varro=36,nobody=2319,sable=3059,pip=1128,oddly=2297,garrick=3082,
 r_bricklayerr=1181,r_mossyjoee=1525,r_fenwickk=1028,r_oatmealboyy=1132,r_juniperrrr=1398,r_tallulahh=2765,r_grubthegrub=1534,r_lilminnoww=2071,r_harrowgatee=1505,r_zevoncaffeine=2790,r_quillonn=1426,r_cobblestonn=2094,
 t_turnipfarmer9=2066,t_marigoldd=2809,t_oldtamm=2646,t_bertthebaker=2074,t_saffyy=1129,t_pickleboat=2045,t_hobnobb=1645,t_wrennly=1848,t_dustymcg=1654,t_elowenn=2179,t_fishmongerfred=1959,t_tilliee=1791)
T=dict(crown=3103,rebel=1132)
def one(d,n,i):
    v=K[i]; j=json.load(urllib.request.urlopen(urllib.request.Request('https://api.mineskin.org/get/uuid/'+v['uuid'],headers={'User-Agent':'AshenTheFox-video/1.0'}),timeout=20)); t=j['data']['texture']; assert t.get('signature'); os.makedirs(d,exist_ok=True); b=urllib.request.urlopen(t['url'].replace('http://','https://'),timeout=15).read(); open(f'{d}/{n}.png','wb').write(b); json.dump(dict(sha1=hashlib.sha1(b).hexdigest(),value=t['value'],signature=t['signature']),open(f'{d}/{n}.png.tex.json','w'),separators=(',',':')); time.sleep(.25); return f"{n}: {v['name']} ({'slim' if j.get('variant')=='slim' or j.get('model')=='slim' else 'classic'})"
if __name__=='__main__':
    O='/home/claude/myth/kit_out'; shutil.rmtree(O+'/vexbot_skins',ignore_errors=True); shutil.rmtree(O+'/vexbot_teamskins',ignore_errors=True)
    print(' | '.join([one(O+'/vexbot_skins',n,i) for n,i in P.items()]+[one(O+'/vexbot_teamskins',n,i) for n,i in T.items()]))
    for d in('vexbot_skins','vexbot_teamskins'):
        s='/home/claude/myth/srv/'+d; shutil.rmtree(s,ignore_errors=True); shutil.copytree(O+'/'+d,s)
