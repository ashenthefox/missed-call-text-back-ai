"""Independent readback of native diagnostic map and item NBT; no real account or world."""
from pathlib import Path
import json,hashlib,gzip,struct,io
P=Path(__file__).resolve().parent;src=P/'NATIVE_MAP_ARCHIVE_IDENTITY_RECEIPT.json';d=json.loads(src.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def readnbt(path):
 b=path.read_bytes();raw=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert len(raw)<2_000_000
 f=io.BytesIO(raw)
 def get(n):
  assert 0<=n<=2_000_000;v=f.read(n);assert len(v)==n;return v
 def n(fmt):return struct.unpack('>'+fmt,get(struct.calcsize(fmt)))[0]
 def st():return get(n('H')).decode('utf8')
 def value(k,depth=0):
  assert depth<40
  if k in (1,2,3,4,5,6):return n({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[k])
  if k==7:return get(n('i'))
  if k==8:return st()
  if k==9:
   z=n('B');l=n('i');assert 0<=l<100000;return [value(z,depth+1)for _ in range(l)]
  if k==10:
   out={}
   while (z:=n('B'))!=0:
    name=st();assert name not in out;out[name]=value(z,depth+1)
   return out
  if k in (11,12):
   l=n('i');assert 0<=l<100000;return [n('i'if k==11 else'q')for _ in range(l)]
  raise AssertionError(k)
 assert n('B')==10;st();v=value(10);assert not f.read(1);return v
raw=P/'native_map_probe_verified'
arrays={f.stem.split('.')[0]:f.read_bytes()for f in raw.glob('*.colors.bin')}
assert len(arrays)==14 and all(len(v)==16384 for v in arrays.values())
assert sum(a!=b for a,b in zip(arrays['A_initial'],arrays['A_updated']))==1
assert arrays['A_initial']==arrays['B_initial_equal_pixels']==arrays['C_locked_snapshot_initial']
assert arrays['A_updated']==arrays['A_restored'] and arrays['B_independent_after_A_update']==arrays['B_restored']==arrays['B_initial_equal_pixels'] and arrays['C_snapshot_after_A_update']==arrays['C_restored_locked']==arrays['C_locked_snapshot_initial']
assert sum(a!=b for a,b in zip(arrays['D_locked_direct_control_initial'],arrays['D_restored_direct_locked']))==1
assert arrays['E_scaled_fresh_empty']==arrays['E_restored_scaled']==bytes(16384)
for rec,arrname in zip(d['native_data_files'],('A_restored','B_restored','C_restored_locked','D_restored_direct_locked','E_restored_scaled')):
 f=P/rec['native_saved_file'];assert sha(f)==rec['sha256'];v=readnbt(f);data=v['data']
 assert v['DataVersion']==rec['data_version'] and sorted(data)==rec['actual_persisted_fields'] and data['colors']==arrays[arrname] and hashlib.sha256(data['colors']).hexdigest()==rec['colors_sha256']
 assert data['xCenter']==rec['center_xz'][0] and data['zCenter']==rec['center_xz'][1]
 assert not set(data)&{'player','player_name','timestamp','created_at','creator','owner'}
for rec in d['item_records']:
 f=P/rec['native_persisted_item_file'];assert sha(f)==rec['sha256'];v=readnbt(f)
 # Native item-stack root contains named component data
 comp=v.get('components',v.get('item',{}).get('components',{}))
 assert comp['minecraft:map_id']==rec['map_id']
 assert sorted(comp)==rec['item_component_keys']
sco=d['cross_storage_numeric_ID_scope'];aa=readnbt(P/sco['copied_archive_file'])['data'];bb=readnbt(P/sco['fresh_namespace_file'])['data']
assert aa['colors']!=bb['colors'] and [aa['xCenter'],aa['zCenter']]==sco['copied_archive_center']and [bb['xCenter'],bb['zCenter']]==sco['fresh_namespace_center']
assert hashlib.sha256(aa['colors']).hexdigest()==sco['copied_archive_color_sha256']and hashlib.sha256(bb['colors']).hexdigest()==sco['fresh_namespace_color_sha256']
out={'scope':'Independent raw synthetic color and native NBT readback. No actual terrain, player presence, global map identity or full world.','source_sha256':sha(src),'color_arrays':len(arrays),'color_bytes':sum(len(v)for v in arrays.values()),'map_compounds_checked':5,'item_compounds_checked':7,'independent_namespace_compounds_checked':2,'A_changed_pixels':1,'D_low_level_locked_direct_changed_pixels':1}
(P/'ROOT_MAP_ARCHIVE_NBT_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
