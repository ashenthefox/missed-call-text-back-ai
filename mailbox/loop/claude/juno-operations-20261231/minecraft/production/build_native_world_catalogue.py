"""Read-only stock-authored save archive index. Never extracts or launches anything."""
from pathlib import Path,PurePosixPath
import json,hashlib,zipfile,stat
p=Path(__file__).resolve().parent;n=p/'03_WORK/NATIVE_TECHNICAL';r=p.parent/'RECOVERED_30DEC'
sha=lambda b:hashlib.sha256(b).hexdigest()
sources=[
(1,'ASHEN_BETA42_NATIVE_STAGED_SAVES_30DEC.zip','beta_native_staged_saves/NATIVE_BETA_STAGED_SAVE_RECEIPT.json','ordinary / near-onset staged, inert Player metadata, no person'),
(1,'ASHEN_BETA1_S05_NATIVE_STAGED_SAVES_30DEC.zip','beta_s05_distant_staged_saves/NATIVE_BETA_S05_STAGED_SAVE_RECEIPT.json','matched distant raw vs populated save anchors; safely authored poses, no travel'),
(3,'ASHEN_WRONG_WORLD_BETA_NATIVE_STATION_SAVE_30DEC.zip','wrong_world_native_station_save/NATIVE_STATION_RECEIPT.json','physical ordinary stock repeater test station, no fictional replay'),
(6,'ASHEN_SIXTH_BETA_NATIVE_ROUTE_DEPOT_SAVE_30DEC.zip','sixth_native_route_depot_save/NATIVE_ROUTE_DEPOT_RECEIPT.json','static four-node depot, empty chests, normal levers, no fictional routing'),
(7,'ASHEN_SEVENTH_BETA_NATIVE_MOSAIC_GALLERY_SAVE_30DEC.zip','seventh_native_mosaic_gallery_save/NATIVE_MOSAIC_GALLERY_RECEIPT.json','original flat artwork gallery, static samples, no consent/transfer claim'),
(9,'ASHEN_NINTH_BETA_NATIVE_GARDEN_SAVE_30DEC.zip','ninth_native_garden_save/NATIVE_GARDEN_SET_RECEIPT.json','stock static garden, local callbacks vs separate authored cross-plot rule'),
(11,'ASHEN_ELEVENTH_BETA_NATIVE_VOID_STATION_SAVE_30DEC.zip','eleventh_native_void_station_save/NATIVE_VOID_STATION_RECEIPT.json','protected source test station, sealed lower area and separate safe surface, no actual descent'),
(12,'ASHEN_TWELFTH_BETA_NATIVE_PRESENCE_STATION_SAVES_30DEC.zip','twelfth_native_presence_station_save/NATIVE_PRESENCE_STATION_RECEIPT.json','empty and actual harmless Cow positive, local matched data only, no acoustic event'),
(13,'ASHEN_THIRTEENTH_BETA_NATIVE_ORIENTATION_STATION_SAVES_30DEC.zip','thirteenth_native_orientation_station_save/NATIVE_ORIENTATION_STATION_RECEIPT.json','clear and blocked source pair, same saved Cow data, direct helper not autonomous AI')]
def verify_archive(zpath,expected):
 seen=set();observed={};docs={}
 with zipfile.ZipFile(zpath)as z:
  assert z.testzip()is None
  for ent in z.infolist():
   name=ent.filename;pp=PurePosixPath(name)
   assert name and '\\'not in name and not pp.is_absolute()and '..'not in pp.parts and ':'not in name
   normalized=str(pp).casefold();assert normalized not in seen;seen.add(normalized)
   assert stat.S_IFMT(ent.external_attr>>16)!=stat.S_IFLNK
   if ent.is_dir():continue
   b=z.read(ent);record={'sha256':sha(b),'bytes':len(b),'crc32':f'{ent.CRC:08x}'}
   if name in expected:assert record['sha256']==expected[name];observed[name]=record
   elif name=='README_IMPORT_FIRST.md':docs[name]=record
   else:raise AssertionError(name)
 assert set(observed)==set(expected)
 return observed,docs
records=[]
for order,zipname,receipt,scope in sources:
 rf=n/receipt;d=json.loads(rf.read_text());worlds=d.get('worlds',[d]);expected={};wrec=[]
 for w in worlds:
  if 'actual_frozen_files'in w:e={q['path']:q['sha256']for q in w['actual_frozen_files']}
  else:e=w['world_file_hashes']
  assert set(e).isdisjoint(expected)
  expected.update(e);assert any(k.endswith('/level.dat')for k in e) and all(k.startswith(w['world']+'/')for k in e)
  wrec.append({'world_name':w['world'],'persisted_native_chunks':w['persisted_chunk_count'],'native_array_hash_count':5*w['persisted_chunk_count'],'native_file_count':len(e),'no_player_tag':w.get('no_player_tag',d.get('no_player_tag','authored inert Player record; no real player'))})
 z=r/zipname;observed,docs=verify_archive(z,expected)
 records.append({'owner_title_order':order,'archive_path':str(z.relative_to(p.parent)),'archive_sha256':sha(z.read_bytes()),'archive_bytes':z.stat().st_size,'source_receipt_path':str(rf.relative_to(p.parent)),'source_receipt_sha256':sha(rf.read_bytes()),'worlds':wrec,'exact_native_files':observed,'readme_files':docs,'scope':scope,'actual_client_capture_verified':False})
totals={'archive_count':len(records),'world_count':sum(len(x['worlds'])for x in records),'native_persisted_chunks':sum(w['persisted_native_chunks']for x in records for w in x['worlds']),'native_array_hashes':sum(w['native_array_hash_count']for x in records for w in x['worlds']),'native_files':sum(w['native_file_count']for x in records for w in x['worlds'])}
assert totals=={'archive_count':9,'world_count':13,'native_persisted_chunks':946,'native_array_hashes':4730,'native_files':82}
out={'schema':'ASHEN_STOCK_NATIVE_WORLD_CATALOGUE_V1','release':'HOLD','archive_validation_scope':'Read-only exact ZIP member hash/CRC/path/symlink checks. No extraction, launch, session/auth, current loader compatibility or actual camera/footage certification. Stage only in separate authorized fresh copies later. Preserve prior source receipts and scope.','totals':totals,'archives':records}
f=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V1.json';f.write_text(json.dumps(out,indent=2)+'\n');print(totals,sha(f.read_bytes()))
