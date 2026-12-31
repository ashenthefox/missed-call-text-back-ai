#!/usr/bin/env python3
"""Independent read-only exact map NBT and item component validation; synthetic sparse fixture only."""
import pathlib,json,hashlib,gzip,struct,io,re,zipfile,csv
P=pathlib.Path(__file__).resolve().parent;D=P.parent;R=P/'native_map_probe_verified'
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
class NBT:
 def __init__(self,b):self.f=io.BytesIO(b);self.nodes=0
 def take(self,n):
  assert 0<=n<=2_000_000;b=self.f.read(n);assert len(b)==n;return b
 def num(self,f):return struct.unpack('>'+f,self.take(struct.calcsize('>'+f)))[0]
 def s(self):return self.take(self.num('H')).decode('utf-8')
 def val(self,t,depth=0):
  self.nodes+=1;assert depth<64 and self.nodes<100000
  if 1<=t<=6:return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return self.take(self.num('i'))
  if t==8:return self.s()
  if t==9:
   typ=self.num('B');n=self.num('i');assert 0<=n<=100000
   return [self.val(typ,depth+1) for _ in range(n)]
  if t==10:
   d={}
   while typ:=self.num('B'):
    key=self.s();assert key not in d;d[key]=self.val(typ,depth+1)
   return d
  if t in (11,12):
   n=self.num('i');assert 0<=n<=100000;return [self.num('i' if t==11 else 'q') for _ in range(n)]
  raise AssertionError(t)
 def read(self):
  assert self.num('B')==10;self.s();q=self.val(10);assert not self.f.read(1);return q
def nbt(p):
 with gzip.open(p,'rb') as f:b=f.read(2_000_001)
 assert len(b)<=2_000_000
 return NBT(b).read()
def raw(name):
 p=R/f'{name}.colors.bin';b=p.read_bytes();assert len(b)==16384;return b
a0=raw('A_initial');b0=raw('B_initial_equal_pixels');c0=raw('C_locked_snapshot_initial');d0=raw('D_locked_direct_control_initial');e0=raw('E_scaled_fresh_empty')
a=raw('A_updated');b=raw('B_independent_after_A_update');c=raw('C_snapshot_after_A_update');d=raw('D_locked_direct_mutation')
expected=bytearray(16384);expected[4+5*128]=12;expected[8+9*128]=24;expected[12+13*128]=36
assert a0==b0==c0==d0==bytes(expected) and e0==bytes(16384)
expectedA=expected[:];expectedA[4+5*128]=45;expectedD=expected[:];expectedD[8+9*128]=57
assert a==bytes(expectedA) and b==c==a0 and d==bytes(expectedD)
assert [raw(x) for x in ('A_restored','B_restored','C_restored_locked','D_restored_direct_locked','E_restored_scaled')]==[a,b,c,d,e0]
logs=[]
for line in (P/'native_map_probe_verified.log').read_text().splitlines():
 m=re.search(r'\b(MAP_(?:REGISTRIES|RECIPE|IDENTITIES|INITIAL|UPDATE|RESTORE)|ITEM_RECORD),.*',line)
 if m:logs.append(next(csv.reader([m.group(0)])))
by={r[0]:r[1:] for r in logs if r[0]!='ITEM_RECORD'}
assert by['MAP_REGISTRIES']==['154','154'] and by['MAP_IDENTITIES']==['0','1','2','3','4','2','9','64','64','minecraft:overworld']
assert by['MAP_INITIAL']==[h(a0)]*4+[h(e0),'true','2']
assert by['MAP_UPDATE']==[h(a)]*3+[h(b),h(c),'1',h(d)]
assert by['MAP_RESTORE']==[h(a),h(b),h(c),h(d),h(e0),'0','5','true','true']
assert 'NATIVE_MAP_ARCHIVE_IDENTITY_PASS' in (P/'native_map_probe_verified.log').read_text()
data=[]
for i,colors in enumerate((a,b,c,d,e0)):
 p=R/'native_map_data/minecraft/maps'/f'{i}.dat';n=nbt(p);assert set(n)=={'data','DataVersion'} and n['DataVersion']==5018
 v=n['data'];assert set(v)==({'dimension','xCenter','zCenter','scale','colors','locked'} if i in (2,3) else {'dimension','xCenter','zCenter','scale','colors'})
 assert v['colors']==colors and v['dimension']=='minecraft:overworld' and v['scale']==(2 if i==4 else 1)
 assert (v['xCenter'],v['zCenter'])==((192,192) if i==4 else (64,64));assert bool(v.get('locked',0))==(i in (2,3))
 data.append({'id':i,'native_saved_file':str(p.relative_to(P)),'sha256':sha(p),'data_version':n['DataVersion'],'actual_persisted_fields':sorted(v),'colors_sha256':h(v['colors']),'scale':v['scale'],'center_xz':[v['xCenter'],v['zCenter']],'dimension':v['dimension'],'locked':bool(v.get('locked',0))})
index=R/'native_map_data/minecraft/maps/last_id.dat';assert nbt(index)=={'data':{'map':5},'DataVersion':5018}
names={'original':0,'clone_1':0,'clone_2_renamed':0,'independent_equal_initial_pixels':1,'locked_snapshot':2,'locked_direct_control':3,'scaled_empty':4};assert {r[1]:int(r[2]) for r in logs if r[0]=='ITEM_RECORD'}==names
items=[]
for name,i in names.items():
 p=R/'native_item_records'/f'{name}.dat';q=nbt(p);assert q['id']=='minecraft:filled_map' and q['count']==1 and q['components']['minecraft:map_id']==i
 if i==0:assert q['components']['minecraft:map_decorations']['diagnostic_target_only']['type']=='minecraft:red_marker'
 else:assert set(q['components'])=={'minecraft:map_id'}
 items.append({'role':name,'native_persisted_item_file':str(p.relative_to(P)),'sha256':sha(p),'map_id':i,'item_component_keys':sorted(q['components']),'diagnostic_display_name':q['components'].get('minecraft:custom_name'),'synthetic_target_decoration':q['components'].get('minecraft:map_decorations')})
assert items[0]['diagnostic_display_name']==items[1]['diagnostic_display_name']!=items[2]['diagnostic_display_name']
jar=D/'official_server_cp/26.3-pre-2/server-26.3-pre-2.jar'
with zipfile.ZipFile(jar) as z:
 recipe=z.read('data/minecraft/recipe/map_cloning.json');assert by['MAP_RECIPE']==['net.minecraft.world.item.crafting.TransmuteRecipe',h(recipe)]
 j=json.loads(recipe);assert j=={'type':'minecraft:crafting_transmute','add_material_count_to_result':True,'group':'map_cloning','input':'#minecraft:clonable_maps','material':'minecraft:map','material_count':{'max':8,'min':1},'result':{}}
 tag=json.loads(z.read('data/minecraft/tags/item/clonable_maps.json'));assert 'minecraft:filled_map' in tag['values']
 cls={k:h(z.read(k+'.class')) for k in ['net/minecraft/world/item/MapItem','net/minecraft/world/item/crafting/TransmuteRecipe','net/minecraft/world/level/saveddata/maps/MapItemSavedData','net/minecraft/world/level/saveddata/maps/MapIndex','net/minecraft/world/level/saveddata/maps/MapId','net/minecraft/world/level/storage/SavedDataStorage','net/minecraft/server/level/ServerLevel','net/minecraft/network/protocol/game/ClientboundMapItemDataPacket']}
static=(P/'map_bytecode.local.txt').read_text();server=(P/'map_server_storage.local.txt').read_text()
inv=static.split('public void inventoryTick(',1)[1].split('public void onCraftedPostProcess(',1)[0];assert inv.index('MapItemSavedData.tickCarriedBy')<inv.index('MapItemSavedData.locked:Z')<inv.index('Method update:')
assert 'Method Level.getMapData:' in static or 'Method net/minecraft/world/level/Level.getMapData:' in static
assert 'Method net/minecraft/server/level/ServerLevel.getFreeMapId:' in static and 'MapItemSavedData.locked:' in static
assert 'MinecraftServer.getDataStorage:' in server and 'SavedDataStorage.get:' in server and 'MapIndex.getNextMapId:' in server
for fld in ('mapId','scale','locked','decorations','colorPatch'):assert re.search(r'private final .* '+fld+r';',server)
scope=None
Q=P/'native_map_scope_probe'
if (P/'native_map_scope_probe.log').is_file():
 s=(P/'native_map_scope_probe.log').read_text()
 if 'MAP_STORAGE_SCOPE_PASS' in s:
  m=re.search(r'MAP_SCOPE,(\d+),(\d+),([a-f0-9]+),([a-f0-9]+),(-?\d+),(-?\d+),(-?\d+),(-?\d+)',s)
  assert m and m.group(1)==m.group(2)=='0' and m.group(3)==h(a) and m.group(3)!=m.group(4)
  p0=Q/'copied_id0.colors.bin';p1=Q/'fresh_id0.colors.bin';assert sha(p0)==m.group(3) and sha(p1)==m.group(4)
  old=Q/'copied_archive/minecraft/maps/0.dat';new=Q/'fresh_namespace/minecraft/maps/0.dat';assert nbt(old)['data']['colors']==p0.read_bytes() and nbt(new)['data']['colors']==p1.read_bytes()
  scope={'both_numeric_ids':0,'copied_archive_color_sha256':sha(p0),'fresh_namespace_color_sha256':sha(p1),'different_record_bytes':True,'copied_archive_center':list(map(int,m.group(5,6))),'fresh_namespace_center':list(map(int,m.group(7,8))),'fresh_namespace_file':str(new.relative_to(P)),'copied_archive_file':str(old.relative_to(P))}
q={'scope':'Actual official modern26.3-pre2 native vanilla clone recipe, data-component item identity, native saved map data/MapIndex storage and native color API with synthetic sparse diagnostic bytes only. No ServerLevel/player/entity/account lookup, no full world save, login or EULA, no real terrain imagery or gameplay.','official_server_bundle_sha256':json.loads((D/'OFFICIAL_SERVER_CP_RECEIPT.json').read_text())['source_bundle_sha256'],'server_inner_jar_sha256':sha(jar),'class_hashes':cls,'recipe_sha256':h(recipe),'actual_recipe':j,'clonable_maps_tag_contains_filled_map':True,'native_clone_output_counts':{'one_blank':2,'eight_blanks':9},'shared_data_id':0,'distinct_equal_initial_pixels_id':1,'native_locked_snapshot_id':2,'separate_locked_direct_api_mutation_control_id':3,'native_scaled_fresh_empty_id':4,'native_data_files':data,'item_records':items,'native_index_file_sha256':sha(index),'next_allocated_id_after_reopen':5,'map_color_count':16384,'native_sparse_A_update_changed_pixels':sum(x!=y for x,y in zip(a,a0)),'native_shared_copies_update_match':True,'native_independent_and_snapshot_unchanged':True,'native_transient_client_decoration_present_before_save':1,'native_transient_client_decoration_after_reopen':0,'cross_storage_numeric_ID_scope':scope,'actual_source_limits':['MapItem.getSavedData resolves stack MAP_ID through Level.getMapData; ServerLevel calls MinecraftServer data storage keyed MapItemSavedData.type(MapId).','MapItem.lockMap stock path allocates new native ID and locked() copies color array; ordinary inventoryTick updates carrier decorations BEFORE locked color update gate. Direct low-level updateColor has no lock check; not tamper-proof.','Native map saved-data schema has center, scale, dimension, color bytes, lock/tracking flags and optional banners/frames, no built-in creator/observation timestamp/current-player proof. Native transient carriedBy/player decorations not persisted as map image identity.','Native update packet ID/scale/locked/decorations/colorPatch lacks capture time or author; a screenshot or copied map does not establish independent sighting or present person.','MapIndex is per storage allocator, IDs measure allocation not observation chronology; no ID-based player/account lookups.'],'source_sha256':sha(P/'NativeMapArchiveIdentityProbe.java'),'verifier_sha256':sha(P/'verify_native_map_archive.py'),'logs':{'verified':sha(P/'native_map_probe_verified.log'),'initial_components_unbound_failure':sha(P/'native_map_probe_initial_unbound_components_failure.log')},'actual_gameplay_verified':False,'actual_person_presence_verified':False}
if scope:q['scope_probe_source_sha256']=sha(P/'NativeMapStorageScopeProbe.java');q['logs']['scope_probe']=sha(P/'native_map_scope_probe.log')
(P/'NATIVE_MAP_ARCHIVE_IDENTITY_RECEIPT.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({'shared_id':q['shared_data_id'],'saved_data_files':len(data),'item_records':len(items),'cross_storage':scope},indent=2))
