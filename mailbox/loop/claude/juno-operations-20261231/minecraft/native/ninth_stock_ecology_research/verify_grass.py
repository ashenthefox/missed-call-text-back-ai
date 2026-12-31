#!/usr/bin/env python3
import pathlib,hashlib,json,csv,zipfile
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[];normalized=[]
for seed in (42,1337):
 lines=list(csv.reader((P/f'seed{seed}.log').read_text().splitlines()))
 assert ['NATIVE_GRASS_PROBE_PASS',str(seed)] in lines
 before=[r for r in lines if r and r[0]=='GRASS_BEFORE']; after=[r for r in lines if r and r[0]=='GRASS_AFTER'];assert len(before)==len(after)==7
 trace=[]
 for b,a in zip(before,after):
  _,s,name,src,target,sc,tc,sl,tl,so,to,dx,selected,invoke,selectedLight,es,et=b
  _,s2,name2,actualSrc,actualTarget,rng,asc,atc=a
  assert s==s2==str(seed) and name==name2
  src,target,sc,tc,sl,tl,so,to,dx,selected,selectedLight,es,et,actualSrc,actualTarget,asc,atc=map(int,[src,target,sc,tc,sl,tl,so,to,dx,selected,selectedLight,es,et,actualSrc,actualTarget,asc,atc])
  assert src==2 and sc==asc and tc==atc and so==(255 if sc==1 else 0) and to==(255 if tc==1 else 0)
  assert sl==(0 if sc==1 else 15) and tl==(0 if tc==1 else 15)
  predictedSrc,predictedTarget=src,target
  r=[] if rng=='-' else [tuple(map(int,x.split(':'))) for x in rng.split(';')]
  if invoke=='false':assert not r
  elif sl<4 and so>2:
   assert len(r)==1 and r[0][0]==4
   if r[0][1]==0:predictedSrc=3
  elif sl>=9:
   assert [x[0] for x in r]==[3,5,3] and [r[0][1]-1,r[1][1]-3,r[2][1]-1]==[dx,0,0]
   if dx==1 and selected==3 and selectedLight>=4 and to<=2:predictedTarget=2
  else:assert not r
  assert (es,et)==(actualSrc,actualTarget)==(predictedSrc,predictedTarget)
  rows.append({'seed':seed,'scenario':name,'native_source_before':src,'native_target_before':target,'native_source_cover':sc,'native_target_cover':tc,'native_source_light':sl,'native_target_light':tl,'native_source_opacity':so,'native_target_opacity':to,'forced_selected_dx':dx,'native_selected_id':selected,'native_selected_light':selectedLight,'manual_stock_callback':invoke=='true','controlled_rng_calls':r,'expected_source_after':es,'expected_target_after':et,'native_source_after':actualSrc,'native_target_after':actualTarget});trace.append((b[2:],a[2:]))
 normalized.append(trace)
assert normalized[0]==normalized[1]
assert {x['scenario'] for x in rows}=={'open_hit','open_rng_miss','open_non_dirt','covered_target','covered_source_decay','covered_source_rng_survival','bright_no_callback'}
jar=P.parent/'client_prereqs/b1.7.3/client.jar'
with zipfile.ZipFile(jar) as z:classes={n:hashlib.sha256(z.read(n)).hexdigest() for n in ('wp.class','uu.class','fd.class','lm.class')}
summary={'seeds':2,'disposable_native_worlds':14,'matched_native_callback_tests':12,'no_callback_controls':2,'successful_native_spread':2,'successful_native_decay':2,'scripted_rng_miss_controls':2,'covered_target_controls':2,'non_dirt_controls':2,'covered_source_nonzero_rng_survival_controls':2,'actual_native_light_not_overridden':True,'normalized_trace_identical_across_seeds':True}
q={'scope':'Exact stock Beta1.7.3 native world block/light APIs and stock grass wp callback invoked manually with explicit scripted Random.nextInt values. Actual native block/light readback, no light override, no full world random-tick pool execution, no natural timing inference, player, client, real world, or gameplay.','source_mechanism':['Native grass ID2 wp randomized flag true; dirt ID3 flag false.','Source above light <4 and opacity>2: call nextInt(4), change source grass to dirt on zero, otherwise return.','Else source above light >=9: exactly one candidate offset x=nextInt(3)-1, y=nextInt(5)-3, z=nextInt(3)-1. Native selected dirt under above light>=4 and opacity<=2 becomes grass.','No candidate when source light4..8 and no decay branch; no stock cross-plot linkage.','Native full world scheduler source loops80 selected block samples per iterated chunk, checks uu.n flag before callback; this test does not exercise that world scheduling/player/chunk inclusion path.'],'summary':summary,'official_client_jar_sha256':sha(jar),'source_class_sha256':classes,'source_sha256':sha(P/'NativeGrassProbe.java'),'verifier_sha256':sha(P/'verify_grass.py'),'native_logs':{f'seed{s}.log':sha(P/f'seed{s}.log') for s in (42,1337)},'rows':rows,'actual_gameplay_verified':False,'world_consciousness_verified':False}
(P/'NATIVE_GRASS_STOCK_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(summary)
