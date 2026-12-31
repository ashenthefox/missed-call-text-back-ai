#!/usr/bin/env python3
"""Re-check actual native readback and separate authored token state against independent fixture model."""
import csv,pathlib,hashlib,json
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
META=[5,11,5,5,11,5,5,11,5]
allrows=[];norm=[];trials=[]
for seed in (42,1337):
 lines=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['AUTHORED_MOSAIC_FIXTURE_PASS',str(seed)] in lines
 blocks=['35:'+str(META[i]) if i in (0,1,2,5,6,7,8) else '0:0' for i in range(9)]
 tags={'mosaic_token_001':0,'mosaic_token_002':1,'mosaic_token_003':2}
 consent=False;seen=set();pending=None;wrote=False;n=0;trace=[];result=[];prev=0
 for r in lines:
  if not r or r[0]!='MOSAIC_ROW':continue
  _,ss,scope,seq,typ,event,token,src,dst,reason,reported_consent,pred,total,s,d,c,native,ledger=r
  seq,src,dst,pred,total,s,d,c=map(int,(seq,src,dst,pred,total,s,d,c))
  assert ss==str(seed) and scope=='AUTHORED_FICTION_FIXTURE' and seq==len(trace)
  if typ=='STOCK_STAGED_ARTWORK_AND_AUTHORED_RECORD_SETUP':assert seq==0 and pending is None
  elif typ=='AUTHORED_FICTIONAL_BUILDER_AUTHORIZATION':
   assert pending is None and reason in ('consent_granted','consent_revoked');consent=reason=='consent_granted';assert pred==0
  elif typ=='STOCK_VIEW_ONLY_READBACK':assert pending is None and pred==0
  elif typ=='PREDICTION_BEFORE_AUTHORED_TRANSFER':
   assert pending is None
   if not consent:expected='consent_required'
   elif event in seen:expected='duplicate_event'
   elif not (0<=src<3 and 3<=dst<6):expected='invalid_source_or_destination'
   elif tags.get(token)!=src:expected='provenance_mismatch'
   elif blocks[src]!='35:'+str(META[src]):expected='invalid_native_source'
   elif blocks[dst]!='0:0':expected='occupied_destination'
   elif META[src]!=META[dst]:expected='material_mismatch'
   else:expected='authorized_matching_transfer'
   assert reason==expected and pred==(reason=='authorized_matching_transfer')
   pending=(event,token,src,dst,reason,pred);wrote=False
  elif typ=='AUTHORED_EXPLICIT_NATIVE_BLOCK_TRANSFER':
   assert pending==(event,token,src,dst,reason,pred) and consent and pred==1 and not wrote and event not in seen
   assert blocks[src]=='35:'+str(META[src]) and blocks[dst]=='0:0'
   blocks[src],blocks[dst]='0:0',blocks[src];tags[token]=dst;seen.add(event);n+=1;wrote=True
  elif typ=='OBSERVED_NATIVE_BLOCK_AND_RECORD_READBACK':
   assert pending==(event,token,src,dst,reason,pred) and wrote==bool(pred)
   result.append({'event':event,'reason':reason,'source':src,'destination':dst,'predicted_transfer':pred,'native_transfer':int(wrote),'consent':consent});pending=None
  elif typ=='FIXTURE_COMPLETE':assert pending is None and n==2 and not consent and seq==34
  else:raise AssertionError(typ)
  assert native.split(';')==blocks
  assert dict((k,int(v)) for k,v in (e.split(':') for e in ledger.split(';')))==tags
  assert reported_consent==str(consent).lower() and total==n
  assert (s,d,c)==(sum(x.startswith('35:') for x in blocks[:3]),sum(x.startswith('35:') for x in blocks[3:6]),sum(x.startswith('35:') for x in blocks[6:]))==(3-n,1+n,3)
  assert all(blocks[i]=='35:'+str(META[i]) for i in (6,7,8))
  if typ=='AUTHORED_EXPLICIT_NATIVE_BLOCK_TRANSFER':assert n==prev+1
  else:assert n==prev
  prev=n
  allrows.append({'seed':seed,'seq':seq,'type':typ,'event':event,'token':token,'source':src,'destination':dst,'reason':reason,'consent':consent,'predicted_transfer':pred,'native_transfer_total':total,'native_source_count':s,'native_destination_count':d,'native_untagged_control_count':c,'native_blocks':blocks.copy(),'authored_tags':tags.copy()});trace.append(r[2:])
 assert len(trace)==35
 assert [x['reason'] for x in result]==['consent_required','invalid_source_or_destination','provenance_mismatch','provenance_mismatch','occupied_destination','material_mismatch','authorized_matching_transfer','duplicate_event','provenance_mismatch','consent_required','authorized_matching_transfer','duplicate_event']
 assert len(seen)==2 and tags=={'mosaic_token_001':3,'mosaic_token_002':4,'mosaic_token_003':2}
 norm.append(trace);trials.append({'seed':seed,'native_readback_rows':len(trace),'transfers':n,'events':result,'source_start_end':[3,1],'destination_start_end':[1,3],'untagged_control_start_end':[3,3]})
assert norm[0]==norm[1]
summary={'seeds':2,'native_readback_rows':len(allrows),'authorized_explicit_native_transfers_total':4,'rejected_events_total':20,'consent_denied_or_revoked_events_total':4,'duplicate_event_rejections_total':4,'untagged_matching_look_controls_unchanged':True,'source_minus1_destination_plus1_per_transfer':True,'source_destination_total_conserved':4,'negative_control_total_each':3,'normalized_trace_identical_across_seeds':True}
q={'scope':'AUTHORED_FICTION_FIXTURE. An explicit fictional artwork provenance and consent controller moves blocks in a disposable in-memory Beta1.7.3 native block test. Real native block ID/metadata readback, separate synthetic tags; not stock automatic transfer, not real person, injury, player, world save, client or gameplay. No human-body imagery. Native consent is not implied: this is an explicitly authored fictional boolean.','summary':summary,'official_client_jar_sha256':sha(P.parent/'client_prereqs/b1.7.3/client.jar'),'source_sha256':sha(P/'AuthoredMosaicFixture.java'),'verifier_sha256':sha(P/'verify_mosaic.py'),'native_log_sha256':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'trials':trials,'rows':allrows,'actual_gameplay_verified':False,'actual_person_harm_or_presence_verified':False}
(P/'NATIVE_AUTHORED_MOSAIC_FIXTURE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n')
print(summary)
