#!/usr/bin/env python3
"""Independent exact raw generator/cache, sign/diagonal key and lifecycle callback receipt verification."""
import csv,hashlib,pathlib,json,zipfile,re
P=pathlib.Path(__file__).resolve().parent;D=P.parent
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
def key(x,z):
 k=(0x80000000 if x<0 else 0)|((x&32767)<<16)|(32768 if z<0 else 0)|(z&32767)
 return k-2**32 if k>=2**31 else k
def read(p):b=p.read_bytes();assert len(b)==32768;return b
def count(b):return {'state_count':len(b),'nonair':sum(v!=0 for v in b),'nonair_nonfluid':sum(v not in (0,8,9,10,11) for v in b)}
stock=(P/'stock_provider_key_disassembly.local.txt').read_text();ok=stock.split('public class ok implements cl',1)[1].split('public class yy',1)[0]
assert 'private java.util.Set a;' in ok and 'InterfaceMethod java/util/Set.add' not in ok
cload=ok.split('public lm c(int, int);',1)[1].split('public lm b(int, int);',1)[0]
bload=ok.split('public lm b(int, int);',1)[1].split('private lm d(int, int);',1)[0]
drain=ok.split('public boolean a();',1)[1].split('public boolean b();',1)[0]
assert 'InterfaceMethod java/util/Set.remove:' in cload and 'InterfaceMethod java/util/Set.remove:' not in bload
assert re.search(r'bipush\s+100',drain) and 'Method lm.f:()V' in drain and 'InterfaceMethod java/util/Map.remove:' in drain and 'InterfaceMethod java/util/List.remove:' in drain
assert 'Method yy.a:(II)I' in cload and 'Method yy.a:(II)I' in bload
rows=[];budget=[];empty=[]
for seed in (42,1337):
 d=P/f'raw_seed{seed}'
 for r in csv.reader((P/f'seed{seed}.log').read_text().splitlines()):
  if not r or r[0] not in ('ALIAS_LIFECYCLE_ROW','CONTROL_ROW'):continue
  typ,s,label=r[:3];s=int(s);ax,az,bx,bz,ka,kb=map(int,r[3:9]);ali=typ=='ALIAS_LIFECYCLE_ROW';assert s==seed and (ka,kb)==(key(ax,az),key(bx,bz)) and ali==(ka==kb)
  names=['A_direct','B_direct','A_first','B_resident']+(['B_reloaded','A_reverse_alias','A_restored'] if ali else ['A_reloaded'])
  paths=[d/f'{label}_{n}.bin' for n in names];arrays=[read(p) for p in paths];hs=list(map(h,arrays));a,b,af,br=arrays[:4];assert a!=b and a==af
  if ali:
   assert len(r)==22 and r[9:13]==['false','true','2','2'] and r[13]==f'{ax}:{az}:{hs[0]}' and r[14]==f'{bx}:{bz}:{hs[1]}' and r[15:]==hs
   assert br==a and arrays[4]==arrays[5]==b and arrays[6]==a
  else:
   assert len(r)==18 and r[9:12]==['true','1','1'] and r[12]==f'{ax}:{az}:{hs[0]}' and r[13:]==hs
   assert br==b and arrays[4]==a
  rows.append({'seed':s,'label':label,'kind':'alias_lifecycle' if ali else 'distinct_key_control','requested_chunk_A':[ax,az],'requested_chunk_B':[bx,bz],'block_origin_A':[ax*16,az*16],'block_origin_B':[bx*16,bz*16],'separation_blocks_xz':[abs(ax-bx)*16,abs(az-bz)*16],'native_key_A':ka,'native_key_B':kb,'direct_raw_difference_states':sum(u!=v for u,v in zip(a,b)),'A_raw':count(a),'B_raw':count(b),'resident_B_is_A':bool(ali),'explicit_loader_cancels_A_queue':bool(ali),'cached_lookup_retains_queue_when_staged':True if ali else None,'native_drain_then_reloads_B_matches_raw':True if ali else None,'reverse_request_A_aliases_reloaded_B':True if ali else None,'second_drain_restores_A_matches_raw':True if ali else None,'distinct_B_untouched_after_A_eviction':True if not ali else None,'actual_origin_save_callbacks':r[13:15] if ali else [r[12]],'hashes':dict(zip(names,hs)),'raw_paths':[str(p.relative_to(P)) for p in paths]})
 for r in csv.reader((P/f'budget_seed{seed}.log').read_text().splitlines()):
  if not r:continue
  if r[0]=='EMPTY_DRAIN_ROW':
   _,s,n,mp,ls,pri,extra,hash_=r;assert int(s)==seed and [int(x) for x in (n,mp,ls,pri,extra)]==[64,1,1,0,0]
   empty.append({'seed':seed,'native_drain_calls_empty_queue':64,'native_resident_entries_retained':1,'save_callbacks':0,'same_alias_object_retained':True,'resident_sha256':hash_})
  elif r[0]=='BUDGET_ROW':
   _,s,queued,first,remain,k,callback,primary,extra,left=r;assert int(s)==seed and [int(v) for v in (queued,first,remain,primary,extra,left)]==[101,100,1,101,101,0]
   x,z,dig=callback.split(':');assert int(k)==key(int(x),int(z)) and len(dig)==64
   budget.append({'seed':seed,'explicit_diagnostic_queued_count':101,'first_native_drain_evictions':100,'first_remaining':1,'actual_remaining_key':int(k),'remaining_callback_origin_sha':callback,'native_primary_save_callbacks_total':101,'native_extra_save_callbacks_total':101,'second_remaining':0})
assert len(rows)==18 and sum(q['kind']=='alias_lifecycle' for q in rows)==12 and len(budget)==len(empty)==2
jar=D/'client_prereqs/b1.7.3/client.jar';assert sha(jar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
with zipfile.ZipFile(jar) as z:hashes={c:h(z.read(c+'.class')) for c in ('ok','yy','fd','lm','yf','bf','kx')}
q={'scope':'Actual official Beta1.7.3 native default ok cache and generator in disposable in-memory Java8 worlds. Explicit reflection stages native private unload queue (not natural scheduling); actual native ok.c/b/a methods, exact returned chunk origins, native save callbacks recorded by no-persistence bf adapter; no actual world/client/gameplay, no visibility, no user data, no auth. Raw generator direct independently invoked.','client_sha256':sha(jar),'classes':hashes,'stock_static_lifecycle':{'default_provider':'ok','key':'yy.a packs independent sign+low15-bit X and Z into int; same signs and differences multiples32768 chunks alias when key resident','queue':'private Set a; inspected exact ok class has no Set.add/public enqueue operation. Tests insert only a known resident key by reflection into disposable diagnostic object; cannot claim stock naturally schedules unload.','explicit_c':'ok.c cancels queued key before map lookup','cached_b':'ok.b map hits bypass c, retain queued key','native_drain_a':'up to100 queued keys; native lm.f and two storage save callbacks then removes map/list/queue; provider cleanup after drain','storage_adapter':'records requested load coords and actual save callback chunk origins/data; returns null deliberately so reload is generator regeneration, no actual persistence.'},'summary':{'seeds':[42,1337],'alias_lifecycle_cases':12,'distinct_key_controls':6,'raw_arrays':sum(len(q['raw_paths']) for q in rows),'raw_bytes':sum(len(q['raw_paths'])*32768 for q in rows),'every_tested_A_B_direct_generator_distinct':True,'native_unload_budget_repetitions':2,'native_empty_drain_repetitions':2,'max_axis_separation_blocks':max(max(q['separation_blocks_xz']) for q in rows)},'rows':rows,'budget_rows':budget,'empty_drain_rows':empty,'sources':{name:sha(P/name) for name in ('BetaBeyondLifecycleProbe.java','BetaBeyondUnloadBudgetProbe.java','verify_beyond_lifecycle.py')},'logs':{name:sha(P/name) for name in ('seed42.log','seed1337.log','budget_seed42.log','budget_seed1337.log')},'prior_cache_history_receipt_sha256':'4385b5279c428acbf3be7b4535709d7c9a84f799f2e8721e2460fd195a87fabc','actual_gameplay_verified':False}
(P/'NATIVE_BETA_BEYOND_CACHE_LIFECYCLE_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(q['summary'],indent=2))
for a in rows:
 if 'beyond_32m' in a['label']:print(a['seed'],a['label'],a['block_origin_B'],a['B_raw'],a['direct_raw_difference_states'])
