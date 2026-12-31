"""Original private acquisition queue; never launches client, changes settings or asserts capture."""
from pathlib import Path
import hashlib,json,re
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
files={v:p/f'11_SHOT_AND_MEDIA_LEDGER_V{v}_CANDIDATE.json' for v in (11,12)}
ledgers={v:json.loads(f.read_text())for v,f in files.items()}
jobs={v:{x['id']:x for x in d['shots']if x['type']=='native_client'}for v,d in ledgers.items()}
assert jobs[11].keys()==jobs[12].keys() and len(jobs[11])==12
# Group capture by authorized native version and matched context, not timeline order.
spec={
 'S01':('BETA_ONSET','Beta 1.7.3',[], 'authentic ordinary/in-range vista before unusual onset; record genuine view setting'),
 'S02':('BETA_ONSET','Beta 1.7.3',['S01'],'same location/seed, slow deliberate turn; if camera changed, repeat the pair'),
 'S03':('BETA_ONSET','Beta 1.7.3',['S01'],'seed42 ordinary-to-onset positive-X pair; disclose actual staged coordinate change'),
 'S05':('BETA_DISTANT','Beta 1.7.3',['S03'],'measured farther samples; label travel versus camera staging, no continuity fabrication'),
 'S07':('BETA_LOOKUP','Beta 1.7.3',['S03'],'source exact adjacent coordinate lookup test, actual supported in-range view only'),
 'S09':('BETA_LOOKUP','Beta 1.7.3',['S07'],'native observed interaction if supported; preserve contradictory source vs client observations'),
 'S10':('MODERN_CONTROL','26.3-pre-2',[],'actual separate version, world seed, exact flags and controls; no upgrade claim'),
 'S11':('MODERN_END','26.3-pre-2',['S10'],'actual loaded seed42 End scene, stable render option from matched native receipt'),
 'S13':('MODERN_END','26.3-pre-2',['S10','S11'],'F03–F06 independent strict proof requirements, actual matched region and rendering'),
 'S15':('MODERN_OVERWORLD','26.3-pre-2',['S10'],'actual seed1337 matched negative-Z scene; revise if final loaded result contradicts raw stage'),
 'S16':('FINAL_SCOPE','both, explicitly separated',['S09','S13','S15'],'only genuine verified evidence matching bounded resolution; independently reject unearned claim'),
 'S17':('FINAL_SCOPE','same as genuine closing landscape',['S16'],'quiet genuine closing viewpoint, native ambience or intentional later sound design; no borrowed music')}
assert set(spec)==set(jobs[11])
queue=[]
for ident,(group,version,deps,job) in spec.items():
 a,b=jobs[11][ident],jobs[12][ident]
 assert a['status']==b['status']=='missing' and 'asset' not in a and 'asset' not in b and a['purpose']==b['purpose'] and a['requires']==b['requires']
 queue.append({'shot':ident,'capture_group':group,'version_required':version,'depends_on':deps,'capture_instruction':job,'purpose':a['purpose'],'edit_windows':{f'V{v}':[jobs[v][ident]['start'],jobs[v][ident]['end']]for v in (11,12)},'native_required_predicates':a['requires'],'scope':'actual verified authorized client only; no rendered data chart or source diagnostic may satisfy','capture_status':'MISSING','acceptance_receipt':None,'actual_client_media':None})
fixed=['actual native build/version readback','authorized real session','exact seed/dimension, flags and loaded-region proof','real camera pose and transition disclosure','render options and actual effective server/heap cap when applicable','actual capture source bytes and decoded frame proof','observed failures retained']
q={'format':'ASHEN_NATIVE_CAPTURE_QUEUE_V1','release':'HOLD','source_ledgers':{f'V{v}':{'path':f.name,'sha256':sha(f)}for v,f in files.items()},'global_native_requirements':fixed,'native_capture_count':12,'completed_native_captures':0,'client_launch_authorized_in_queue':False,'capture_order':queue,'scope':'Private handoff planning; no native capture, no settings changes, no renderer/FPS or upload claim. This queue does not grant any authorization.'}
def verify(obj):
 assert obj['format']==q['format'] and obj['release']=='HOLD' and obj['client_launch_authorized_in_queue'] is False
 assert obj['native_capture_count']==12 and obj['completed_native_captures']==0
 assert obj['source_ledgers']==q['source_ledgers'] and obj['global_native_requirements']==fixed
 seen=set()
 for r in obj['capture_order']:
  i=r['shot'];assert i not in seen and i in spec;assert set(r['depends_on'])<=seen;seen.add(i)
  assert r['capture_status']=='MISSING' and r['acceptance_receipt'] is None and r['actual_client_media'] is None
  assert r['edit_windows']=={f'V{v}':[jobs[v][i]['start'],jobs[v][i]['end']]for v in (11,12)}
  assert r['native_required_predicates']==jobs[11][i]['requires'] and r['purpose']==jobs[11][i]['purpose']
  assert [r['capture_group'],r['version_required'],r['depends_on'],r['capture_instruction']]==list(spec[i])
 assert seen==set(spec)
verify(q)
tests={}
for neg in ('fake_client','fake_receipt','publication','wrong_version','wrong_window','dependency_change','duplicate','ledger_hash','fake_complete','launch_permission'):
 x=json.loads(json.dumps(q));r=x['capture_order'][0]
 if neg=='fake_client':r['actual_client_media']='source_chart.mp4'
 elif neg=='fake_receipt':r['acceptance_receipt']={'claim':'accepted'}
 elif neg=='publication':x['release']='PASS'
 elif neg=='wrong_version':r['version_required']='26.3-pre-2'
 elif neg=='wrong_window':x['capture_order'][-1]['edit_windows']['V12']=[424,451]
 elif neg=='dependency_change':r['depends_on']=['S17']
 elif neg=='duplicate':x['capture_order'][-1]=x['capture_order'][0]
 elif neg=='ledger_hash':x['source_ledgers']['V11']['sha256']='0'*64
 elif neg=='fake_complete':x['completed_native_captures']=12
 else:x['client_launch_authorized_in_queue']=True
 try:verify(x)
 except AssertionError:tests[neg]='rejected'
 else:raise AssertionError(neg)
out=p/'NATIVE_CAPTURE_QUEUE_V1.json';out.write_text(json.dumps(q,indent=2)+'\n')
rec={'queue_sha256':sha(out),'native_jobs':12,'captures_verified':0,'source_ledgers':q['source_ledgers'],'negative_tests':tests,'scope':q['scope']}
(p/'NATIVE_CAPTURE_QUEUE_V1_RECEIPT.json').write_text(json.dumps(rec,indent=2)+'\n');print(json.dumps(rec,indent=2))
