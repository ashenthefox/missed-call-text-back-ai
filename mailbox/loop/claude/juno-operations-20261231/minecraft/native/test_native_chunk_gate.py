#!/usr/bin/env python3
'''Synthetic tests for the read-only parser, never native gameplay evidence.'''
import json,struct,tempfile,pathlib,zlib,unittest,hashlib,math,io
from read_native_chunks import *
P=pathlib.Path
def h(s):b=s.encode();return struct.pack('>H',len(b))+b
def tag(t,name,b):return bytes([t])+h(name)+b
def i(v):return struct.pack('>i',v)
def b(v):return struct.pack('>b',v)
def nbt_root(payload):return b'\x0a\x00\x00'+payload+b'\x00'
def listtag(t,seq):return bytes([t])+i(len(seq))+b''.join(seq)
def longarr(seq):return i(len(seq))+b''.join(struct.pack('>Q',x&((1<<64)-1)) for x in seq)
def modern_nbt(cx,cz,dimension='the_end',status='minecraft:full',data_version=5018,missing=False,mixed=False,wrong_palette=False):
 mn,height=MODERN_DIMENSIONS[dimension];sections=[]
 for sy in range(mn//16,(mn+height)//16):
  if missing and sy==mn//16:continue
  pal=[tag(8,'Name',h('minecraft:air'))+b'\0']; states=b''
  if mixed and sy==mn//16:
   pal+=[tag(8,'Name',h('minecraft:stone'))+b'\0',tag(8,'Name',h('minecraft:water'))+b'\0']; vals=[0]*4096
   vals[0]=1;vals[1]=2;vals[-1]=15 if wrong_palette else 1
   longs=[sum(vals[idx+j]<<(j*4) for j in range(16)) for idx in range(0,4096,16)];states=tag(12,'data',longarr(longs))
  bs=tag(9,'palette',listtag(10,pal))+states+b'\0'
  sections.append(tag(1,'Y',b(sy))+tag(10,'block_states',bs)+b'\0')
 return nbt_root(tag(3,'DataVersion',i(data_version))+tag(3,'xPos',i(cx))+tag(3,'zPos',i(cz))+tag(8,'Status',h(status))+tag(9,'sections',listtag(10,sections)))
def beta_nbt(cx,cz,populated=1,blocks=True):
 v=bytearray(32768)
 if blocks:v[0]=1;v[1]=8;v[(2*16+3)*128+127]=7
 q=tag(3,'xPos',i(cx))+tag(3,'zPos',i(cz))+tag(1,'TerrainPopulated',b(populated))+tag(7,'Blocks',i(len(v))+bytes(v))+b'\0';return nbt_root(tag(10,'Level',q))
def fixture_region(d,cx,cz,raw,legacy=False,mode=2):
 p=d/f'r.{cx//32}.{cz//32}.{ "mcr" if legacy else "mca"}';d.mkdir(parents=True,exist_ok=True);comp=zlib.compress(raw) if mode==2 else raw;record=i(len(comp)+1)+bytes([mode])+comp;ns=math.ceil(len(record)/4096);assert ns<=255
 head=bytearray(8192);idx=(cx%32)+32*(cz%32);head[4*idx:4*idx+4]=bytes([0,0,2,ns]);head[4096+4*idx:4100+4*idx]=i(123);p.write_bytes(head+record+bytes(ns*4096-len(record)));return p
class GateTests(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.w=P(self.t.name);(self.w/'level.dat').write_bytes(b'SYNTHETIC ONLY')
 def tearDown(self):self.t.cleanup()
 def modern(self,cx,cz,**kwargs):return fixture_region(self.w/'dimensions/minecraft/the_end/region',cx,cz,modern_nbt(cx,cz,**kwargs))
 def call(self,cx,cz,radius=0,build='26.3-pre-2',dim='the_end'):return audit(self.w,build,dim,cx*16,cz*16,radius,5018 if build!='b1.7.3' else None)
 def test_complete_air(self):
  self.modern(3,5);r=self.call(3,5);self.assertEqual(r['complete_chunks'],1);m=r['results'][0]['measurement'];self.assertEqual(m['non_air'],0);self.assertEqual(m['block_count'],65536);self.assertEqual(m['occupancy_interpretation'],'ALL_AIR_MEASURED')
 def test_mixed(self):
  self.modern(3,5,mixed=True);m=self.call(3,5)['results'][0]['measurement'];self.assertEqual((m['non_air'],m['non_air_nonfluid'],m['fluids']),(3,2,1));self.assertEqual(m['column_top_nonfluid_y_z16x'][0],0);self.assertEqual(m['column_top_nonfluid_y_z16x'][-1],15)
 def test_negative_chunk(self):self.modern(-1,-33);self.assertEqual(self.call(-1,-33)['complete_chunks'],1)
 def test_actual_compact_string_palette(self):
  self.assertEqual(unpack_section({'block_states':{'palette':['minecraft:air']}}),['minecraft:air']*4096)
  data=[0]*256;data[0]=1;v=unpack_section({'block_states':{'palette':['minecraft:air','minecraft:end_stone'],'data':data}});self.assertEqual(v[:2],['minecraft:end_stone','minecraft:air'])
 def test_actual_heterogeneous_palette_wrapper(self):
  data=[0]*256;data[0]=1;v=unpack_section({'block_states':{'palette':[{'':'minecraft:oak_log'},{'id':'minecraft:oak_leaves','properties':{'waterlogged':'false'}}],'data':data}});self.assertEqual(v[:2],['minecraft:oak_leaves','minecraft:oak_log'])
 def test_invalid_compact_registry_id(self):
  with self.assertRaises(Invalid):unpack_section({'block_states':{'palette':['unqualified-or-invalid']}})
 def test_missing_region(self):self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_missing_chunk(self):self.modern(3,5);self.assertEqual(self.call(4,5)['complete_chunks'],0)
 def test_partial_status(self):self.modern(3,5,status='minecraft:features');self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_wrong_data_version(self):self.modern(3,5,data_version=5017);self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_missing_section(self):self.modern(3,5,missing=True);self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_bad_palette(self):self.modern(3,5,mixed=True,wrong_palette=True);self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_grid_incomplete(self):self.modern(3,5);r=self.call(3,5,1);self.assertEqual(r['total_chunks'],9);self.assertEqual(r['complete_chunks'],1)
 def test_beta_mixed(self):
  fixture_region(self.w/'region',-1,-1,beta_nbt(-1,-1),legacy=True);r=self.call(-1,-1,build='b1.7.3',dim='overworld');self.assertEqual(r['complete_chunks'],1);m=r['results'][0]['measurement'];self.assertEqual((m['non_air'],m['non_air_nonfluid'],m['fluids']),(3,2,1));self.assertEqual(m['column_top_nonfluid_y_z16x'][3*16+2],127)
 def test_beta_partial(self):
  fixture_region(self.w/'region',-1,-1,beta_nbt(-1,-1,0),legacy=True);r=self.call(-1,-1,build='b1.7.3',dim='overworld');self.assertEqual(r['complete_chunks'],0)
 def test_corrupted_compression(self):
  fixture_region(self.w/'dimensions/minecraft/the_end/region',3,5,modern_nbt(3,5),mode=4);r=self.call(3,5);self.assertEqual(r['complete_chunks'],0)
 def test_wrong_coordinate(self):
  fixture_region(self.w/'dimensions/minecraft/the_end/region',3,5,modern_nbt(9,10));self.assertEqual(self.call(3,5)['complete_chunks'],0)
 def test_corrupted_region(self):
  p=self.modern(3,5);p.write_bytes(p.read_bytes()[:-500]);self.assertEqual(self.call(3,5)['complete_chunks'],0)
if __name__=='__main__':unittest.main(verbosity=2)
