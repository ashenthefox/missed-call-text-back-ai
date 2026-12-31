#!/usr/bin/env python3
import pathlib,hashlib,json,csv,gzip,io,struct,zipfile,uuid
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class NBT:
 def __init__(self,b):self.f=io.BytesIO(b);self.nodes=0
 def take(self,n):
  assert 0<=n<=2_000_000;b=self.f.read(n);assert len(b)==n;return b
 def num(self,f):return struct.unpack('>'+f,self.take(struct.calcsize('>'+f)))[0]
 def s(self):return self.take(self.num('H')).decode()
 def val(self,t,d=0):
  self.nodes+=1;assert d<50 and self.nodes<50000
  if 1<=t<=6:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.take(self.num('i'))
  if t==8:return self.s()
  if t==9:
   k=self.num('B');n=self.num('i');assert 0<=n<=50000;return [self.val(k,d+1) for _ in range(n)]
  if t==10:
   x={}
   while k:=self.num('B'):
    n=self.s();assert n not in x;x[n]=self.val(k,d+1)
   return x
  if t in (11,12):
   n=self.num('i');assert 0<=n<=50000;return [self.num('i' if t==11 else 'q') for _ in range(n)]
  raise AssertionError(t)
 def read(self):
  assert self.num('B')==10;self.s();q=self.val(10);assert not self.f.read(1);return q
def nbt(p):
 with gzip.open(p,'rb') as f:b=f.read(2_000_001)
 assert len(b)<=2_000_000;return NBT(b).read()
A='00000000-0000-0000-0000-0000000000c9';B='00000000-0000-0000-0000-0000000000ca'
prior=P.parent/'tenth_stock_dog_research/NATIVE_MODERN_WOLF_METADATA_CODEC_RECEIPT.json'
assert sha(prior)=='907100c5c8d91edfa2baf3c17810ce681fc4c9ea1422f9f9496887c31c106f31'
source_records={name:nbt(P.parent/'tenth_stock_dog_research/modern_codec_data'/name) for name in ['same_name_collar_a.dat','same_name_collar_b.dat']}
animal_meta={A:source_records['same_name_collar_a.dat'],B:source_records['same_name_collar_b.dat']}
log=(P/'native_shelter.log').read_text();assert 'AUTHORED_SHELTER_LEDGER_PASS' in log
allrows=[];norm=[];trials=[]
for run in ('run1','run2'):
 pens=[A,B,None];seen=set();pending=None;wrote=False;n=0;trace=[];results=[]
 for r in csv.reader(log.splitlines()):
  if not r or r[0]!='SHELTER_ROW' or r[1]!=run:continue
  _,rr,seq,phase,event,authorized,dog,src,dst,reason,pred,count,*reported=r
  seq,src,dst,count=map(int,(seq,src,dst,count));assert seq==len(trace)
  assert authorized in ('true','false') and pred in ('true','false');auth=authorized=='true';prediction=pred=='true'
  if phase=='AUTHORED_SHELTER_SETUP':assert seq==0
  elif phase=='PREDICT_BEFORE_AUTHORED_MOVE':
   assert pending is None
   if not auth:expected='fictional_authorization_required'
   elif event in seen:expected='duplicate_event'
   elif not (0<=src<3 and 0<=dst<3 and src!=dst):expected='invalid_pen'
   elif dog not in animal_meta or pens[src]!=dog:expected='identity_or_source_mismatch'
   elif pens[dst] is not None:expected='destination_occupied'
   else:expected='authorized_recorded_move'
   assert reason==expected and prediction==(reason=='authorized_recorded_move')
   pending=(event,auth,dog,src,dst,reason,prediction);wrote=False
  elif phase=='AUTHORED_EXPLICIT_LEDGER_MOVE':
   assert pending==(event,auth,dog,src,dst,reason,prediction) and auth and prediction and not wrote
   assert pens[src]==dog and pens[dst] is None and event not in seen;seen.add(event);pens[src]=None;pens[dst]=dog;n+=1;wrote=True
  elif phase=='OBSERVED_NATIVE_CODEC_LEDGER_READBACK':
   assert pending==(event,auth,dog,src,dst,reason,prediction) and wrote==prediction
   results.append({'event':event,'reason':reason,'native_pens_after':[x or '-' for x in pens],'fictional_move':wrote});pending=None
  elif phase=='FIXTURE_COMPLETE':assert pending is None and pens==[B,A,None] and n==3
  else:raise AssertionError(phase)
  assert count==n and reported==[x or '-' for x in pens]
  p=P/'native_shelter_records'/run/f'{seq:03d}.dat';raw=nbt(p)
  exp={'scope':'AUTHORED_FICTION_SHELTER_LEDGER','run':run,'sequence':seq,'phase':phase,'event':event,'authorized':int(auth),'dog':dog,'from':src,'to':dst,'reason':reason,'predicted_move':int(prediction),'move_count':n}
  for key,value in zip(('REST_A','REST_B','SPARE'),pens):
   if value is not None:exp[key]=animal_meta[value]['UUID']
  for key,value in [('DOG_A',A),('DOG_B',B)]:
   exp[key]={k:animal_meta[value][k] for k in ('UUID','Owner','CollarColor','CustomName')}
  assert raw==exp
  allrows.append({'run':run,'seq':seq,'phase':phase,'event':event,'authorized_fictional':auth,'dog_uuid':dog,'source_pen':src,'destination_pen':dst,'reason':reason,'predicted_move':prediction,'authored_moves_total':n,'native_codec_pen_uuid':reported,'native_record_file':str(p.relative_to(P)),'native_record_sha256':sha(p)});trace.append(r[2:])
 assert [e['reason'] for e in results]==['fictional_authorization_required','identity_or_source_mismatch','destination_occupied','authorized_recorded_move','duplicate_event','identity_or_source_mismatch','authorized_recorded_move','invalid_pen','authorized_recorded_move','duplicate_event']
 assert len(trace)==25 and len(list((P/'native_shelter_records'/run).glob('*.dat')))==25
 norm.append(trace);trials.append({'run':run,'authored_move_count':n,'native_codec_records':len(trace),'events':results,'initial_rest_a':A,'final_rest_a':B,'final_rest_b':A})
assert norm[0]==norm[1]
summary={'independent_replicates':2,'actual_native_codec_ledger_records':len(allrows),'authorized_explicit_fictional_moves':6,'rejected_events':14,'unchanged_owner_animal_name_collar_metadata':True,'same_appearance_rest_a_different_uuid_after_authorized_move':True,'both_animals_always_represented_in_ledger':True,'normalized_repeated_trace_identical':True}
q={'scope':'AUTHORED_FICTION_SHELTER_LEDGER using exact prior synthetic native modern codec data, actual native codec NBT persistence/readback of fictional pen assignment changes, no actual animal/entity/owner movement, no real people, harm, player, client or gameplay. Authorization is an explicit fictional parameter, not real permission or cryptographic signature. Native wolf behavior not tested.','summary':summary,'prior_modern_native_codec_receipt_sha256':sha(prior),'prior_raw_native_codec_files':{n:sha(P.parent/'tenth_stock_dog_research/modern_codec_data'/n) for n in source_records},'source_sha256':sha(P/'AuthoredShelterLedger.java'),'verifier_sha256':sha(P/'verify_shelter.py'),'native_log_sha256':sha(P/'native_shelter.log'),'trials':trials,'rows':allrows,'actual_gameplay_verified':False}
(P/'NATIVE_AUTHORED_SHELTER_LEDGER_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
