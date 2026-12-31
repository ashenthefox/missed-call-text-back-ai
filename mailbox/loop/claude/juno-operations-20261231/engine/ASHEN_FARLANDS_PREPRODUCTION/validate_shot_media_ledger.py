"""Validate exact shot ledger and source assets; no native content promoted."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
def check(data):
 assert data['release']=='HOLD'
 s=data['shots'];assert s and len({r['id'] for r in s})==len(s)
 last=0;source=0;media=0;missing=0
 for r in s:
  assert r['start']==last and r['end']>r['start'];last=r['end']
  assert r['requires']
  status=r['status'];assert status in ('missing','source_graphic_verified','media_verified')
  if status=='missing':missing+=1;assert 'asset' not in r
  else:
   a=(P/r['asset']).resolve();assert a.is_relative_to(P.resolve()) and a.is_file()
   assert hashlib.sha256(a.read_bytes()).hexdigest()==r['sha256']
   assert r['type'].startswith('source_data_')
   if status=='media_verified':
    media+=1
    rp=(P/r['media_receipt']).resolve();assert rp.is_relative_to(P.resolve()) and rp.is_file()
    rec=json.loads(rp.read_text());assert rec['asset_sha256' if 'asset_sha256' in rec else 'sha256']==r['sha256']
    assert rec['duration_s']==r['end']-r['start'] and rec['frames_decoded']==rec['duration_s']*rec['fps']
    assert rec['fps']==30
   else:source+=1
  if r.get('graphic_phases'):
   assert status in ('source_graphic_verified','media_verified') and sum(q['seconds'] for q in r['graphic_phases'])==r['end']-r['start']
   for q in r['graphic_phases']:
    qpath=(P/q['asset']).resolve();assert qpath.is_relative_to(P.resolve()) and qpath.is_file();assert hashlib.sha256(qpath.read_bytes()).hexdigest()==q['sha256'];assert q['scope'] and q['seconds']>0
  if r['type']=='native_client':assert status=='missing'
 assert len(s)==source+media+missing
 return {'planned_shots':len(s),'plan_seconds':last,'native_shots_missing':missing,'source_graphic_uses':source,'verified_rendered_explanatory_video_uses':media,'release':'HOLD'}
if __name__=='__main__':
 d=json.loads((P/'11_SHOT_AND_MEDIA_LEDGER.json').read_text())
 print(json.dumps(check(d),indent=2))
 # Adversarial negative controls
 for mutate in ('native_promotion','gap','bad_hash','release','duplicate','phase_hash','phase_duration'):
  x=json.loads(json.dumps(d))
  if mutate=='native_promotion':x['shots'][0]['status']='media_verified';x['shots'][0]['asset']=x['shots'][7]['asset'];x['shots'][0]['sha256']=x['shots'][7]['sha256'];x['shots'][0]['media_receipt']=x['shots'][7]['media_receipt']
  elif mutate=='gap':x['shots'][3]['start']+=1
  elif mutate=='bad_hash':x['shots'][3]['sha256']='0'*64
  elif mutate=='release':x['release']='PASS'
  elif mutate=='phase_hash':next(r for r in x['shots'] if r['id']=='S15B')['graphic_phases'][1]['sha256']='0'*64
  elif mutate=='phase_duration':next(r for r in x['shots'] if r['id']=='S15B')['graphic_phases'][1]['seconds']+=1
  else:x['shots'][1]['id']=x['shots'][0]['id']
  try:check(x)
  except AssertionError:pass
  else:raise AssertionError(mutate+' unexpectedly accepted')
 print('7 negative controls rejected')
