"""Additive source readability patch, no runtime, no previous ledger mutation."""
from pathlib import Path
import json,hashlib,subprocess
from validate_shot_media_ledger import check
p=Path(__file__).resolve().parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
base=p/'11_SHOT_AND_MEDIA_LEDGER_V12_CANDIDATE.json';assert sha(base)=='f50455da1258624a75e46432365c55c4843cb3b8c889bde17bc9f40fec40ea29'
d=json.loads(base.read_text());d['version']=13;d['source_parent_sha256']=sha(base)
d['scope']='Same timeline as optional V12, separately improved phone typography at S08, precise support scope at S14C, explicit older two configurations at S15B. Seven verified silent source clips119s, 12 actual client shots missing, no final voice or publication. V11 default and V12 optional remain unchanged.'
update={
'S08':('05_EVIDENCE_VISUALS/BETA_WORLD_ACCESSOR_PHONE_V2_1080p30.mp4','05_EVIDENCE_VISUALS/BETA_WORLD_ACCESSOR_PHONE_V2_RECEIPT.json','phases','05_EVIDENCE_VISUALS/'),
'S14C':('05_EVIDENCE_VISUALS/S14C_DENSITY_SUPPORT_V2_SOURCE_1080p30.mp4','05_EVIDENCE_VISUALS/S14C_DENSITY_SUPPORT_V2_SOURCE_RECEIPT.json','phases','05_EVIDENCE_VISUALS/'),
'S15B':('14_PHONE_READABLE_EVIDENCE/S15B_SCOPE_CORRECTED_V2_SOURCE_1080p30.mp4','14_PHONE_READABLE_EVIDENCE/S15B_SCOPE_CORRECTED_V2_SOURCE_RECEIPT.json','graphic_phases','')}
for s in d['shots']:
 if s['id']not in update:continue
 asset,receipt,key,prefix=update[s['id']];q=json.loads((p/receipt).read_text());assert sha(p/asset)==q['asset_sha256']
 old={k:s[k]for k in ('asset','sha256','media_receipt')};s['prior_v12_verified_source_video']=old
 s.update(asset=asset,sha256=q['asset_sha256'],media_receipt=receipt,graphic_phases=[dict(asset=prefix+f['asset'],sha256=f.get('asset_sha256',f.get('sha256')),seconds=f['seconds'],scope=f['scope'])for f in q[key]])
 if s['id']=='S15B':s['purpose']='Older actual two-configuration initial noise-fill reappearance example, explicitly both master/flag OFF vs ON; later separate matched pre-decoration seed comparison. Not toggle-only isolation, not current seed20261230 or FULL.'
 s['requires']=list(dict.fromkeys([*s['requires'],'phone_scope_label_and_readability_verified']))
out=p/'11_SHOT_AND_MEDIA_LEDGER_V13_PHONE_SCOPE_CANDIDATE.json';out.write_text(json.dumps(d,indent=2)+'\n')
v=check(d);assert (v['planned_shots'],v['plan_seconds'],v['native_shots_missing'],v['verified_rendered_explanatory_video_uses'])==(20,466,12,7)
src=json.loads(base.read_text());assert [(x['id'],x['start'],x['end'],x['type'],x['status'])for x in d['shots']]==[(x['id'],x['start'],x['end'],x['type'],x['status'])for x in src['shots']]
for old,new in zip(src['shots'],d['shots']):
 if old['id']not in update:assert old==new
 else:assert old['sha256']!=new['sha256'] and sha(p/old['asset'])==old['sha256']
neg=[]
for name in ('promote_native','publish','phase_bad','phase_time','asset_bad','duplicate','gap'):
 x=json.loads(json.dumps(d));t=next(q for q in x['shots']if q['id']=='S08')
 if name=='promote_native':x['shots'][0].update({k:t[k]for k in ('status','asset','sha256','media_receipt')})
 elif name=='publish':x['release']='READY'
 elif name=='phase_bad':t['graphic_phases'][0]['sha256']='0'*64
 elif name=='phase_time':t['graphic_phases'][0]['seconds']+=1
 elif name=='asset_bad':t['sha256']='0'*64
 elif name=='duplicate':x['shots'][-1]['id']=x['shots'][0]['id']
 else:t['start']+=1
 try:check(x)
 except (AssertionError,KeyError):neg.append(name)
 else:raise AssertionError(name)
v.update(ledger_sha256=sha(out),v12_parent_sha256=sha(base),corrected_source_shots=sorted(update),same_timeline=True,prior_assets_exact=True,negatives_rejected=neg)
(p/'05_EVIDENCE_VISUALS/V13_PHONE_SCOPE_LEDGER_RECEIPT.json').write_text(json.dumps(v,indent=2)+'\n')
print(v)
