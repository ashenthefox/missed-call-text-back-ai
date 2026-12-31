"""Additive exact read-only archive catalogue; V1 original intact, optional variant labeled."""
from pathlib import Path,PurePosixPath
import json,hashlib,zipfile,stat
p=Path(__file__).resolve().parent;r=p.parent/'RECOVERED_30DEC';n=p/'03_WORK/NATIVE_TECHNICAL'
sha=lambda b:hashlib.sha256(b).hexdigest()
old=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V1.json';a=json.loads(old.read_text());assert sha(old.read_bytes())=='e805e6d485f892905277e4529c1d7c503968513301e2134fc95110bb5d4c0e9b'
# Keep base V1 exact and verify all its raw archives again.
for v in a['archives']:
 z=p.parent/v['archive_path'];assert sha(z.read_bytes())==v['archive_sha256']
 with zipfile.ZipFile(z)as f:
  assert f.testzip()is None
  for k,info in v['exact_native_files'].items():assert sha(f.read(k))==info['sha256']
source=n/'wrong_world_native_station_exterior_addon/NATIVE_STATION_EXTERIOR_RECEIPT.json';d=json.loads(source.read_text())
name='ASHEN_WRONG_WORLD_BETA_NATIVE_STATION_EXTERIOR_SAVE_30DEC.zip';zpath=r/name;entries={};seen=set()
with zipfile.ZipFile(zpath)as z:
 assert z.testzip()is None
 for ent in z.infolist():
  k=ent.filename;b=PurePosixPath(k);norm=str(b).casefold()
  assert k and '\\'not in k and not b.is_absolute()and '..'not in b.parts and ':'not in k and norm not in seen;seen.add(norm)
  assert stat.S_IFMT(ent.external_attr>>16)!=stat.S_IFLNK
  if ent.is_dir():continue
  data=z.read(ent);assert k in d['world_file_hashes'] and sha(data)==d['world_file_hashes'][k]
  entries[k]={'sha256':sha(data),'bytes':len(data),'crc32':f'{ent.CRC:08x}'}
assert set(entries)==set(d['world_file_hashes']) and len(entries)==7 and d['persisted_chunk_count']==64
v={'owner_title_order':3,'archive_path':str(zpath.relative_to(p.parent)),'archive_sha256':sha(zpath.read_bytes()),'archive_bytes':zpath.stat().st_size,'source_receipt_path':str(source.relative_to(p.parent)),'source_receipt_sha256':sha(source.read_bytes()),'worlds':[{'world_name':d['world'],'persisted_native_chunks':64,'native_array_hash_count':320,'native_file_count':7,'no_player_tag':True}],'exact_native_files':entries,'scope':'Optional fresh original station working-copy exterior upgrade, 5848 existing authored cells intact, 149 actual native changes with callback side effects. No door/replay, no actual walking/client. Not an additional unique story or selected automatically.','actual_client_capture_verified':False,'variant_of_owner_title':3}
out={'schema':'ASHEN_STOCK_NATIVE_WORLD_CATALOGUE_V2','release':'HOLD','previous_catalogue_sha256':sha(old.read_bytes()),'base_catalogue':a,'optional_variants':[v],'aggregate_archive_overlap_included':True,'totals_including_optional_variants':{'archive_count':10,'world_count':14,'native_persisted_chunks':1010,'native_array_hashes':5050,'native_files':89},'scope':'Count includes optional version of an existing physical set, not distinct story or independent generated terrain. Read-only hash/CRC/path, no extraction, no actual client or scene acceptance.'}
f=p/'ACTUAL_NATIVE_WORLD_CATALOGUE_V2.json';f.write_text(json.dumps(out,indent=2)+'\n');print(out['totals_including_optional_variants'],sha(f.read_bytes()))
