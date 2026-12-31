#!/usr/bin/env python3
'''Read-only occupancy evidence from generated Minecraft chunk saves.
Requires a CLOSED, isolated, native-generated world. Missing/corrupt/partial chunks
are UNKNOWN, never empty. No game assets, code, world mutations, or fabricated footage.
Supports b1.7.3 McRegion block arrays and 26.3-pre-2 modern palette sections.
'''
import argparse, collections, gzip, hashlib, io, json, math, pathlib, re, struct, sys, zlib
P=pathlib.Path
AIR={'minecraft:air','minecraft:cave_air','minecraft:void_air'}
FLUID={'minecraft:water','minecraft:lava'}
MODERN_DIMENSIONS={'overworld':(-64,384),'the_nether':(0,256),'the_end':(0,256)}
MAX_NBT=16<<20
class Invalid(ValueError): pass
class NBT:
    def __init__(self,data): self.f=io.BytesIO(data);self.nodes=0
    def take(self,n):
        if n<0 or n>MAX_NBT:raise Invalid('NBT length out of bounds')
        b=self.f.read(n)
        if len(b)!=n:raise Invalid('truncated NBT')
        return b
    def num(self,fmt):return struct.unpack('>'+fmt,self.take(struct.calcsize('>'+fmt)))[0]
    def string(self):return self.take(self.num('H')).decode('utf-8','surrogateescape')
    def length(self):
        n=self.num('i')
        if n<0 or n>MAX_NBT:raise Invalid('bad NBT list length')
        return n
    def tag(self,t,depth=0):
        self.nodes+=1
        if depth>64 or self.nodes>2_000_000:raise Invalid('NBT structural limit')
        if t in (1,2,3,4,5,6):return self.num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
        if t==7:return self.take(self.length())
        if t==8:return self.string()
        if t==9:
            at=self.num('B'); n=self.length()
            if at==0 and n:raise Invalid('nonempty END list')
            return [self.tag(at,depth+1) for _ in range(n)]
        if t==10:
            d={}
            while at:=self.num('B'):
                n=self.string()
                if n in d:raise Invalid('duplicate NBT key')
                d[n]=self.tag(at,depth+1)
            return d
        if t in (11,12):
            n=self.length(); width=4 if t==11 else 8
            return [v[0] for v in struct.iter_unpack('>i' if t==11 else '>q',self.take(n*width))]
        raise Invalid('unsupported tag '+str(t))
    def read(self):
        if self.num('B')!=10:raise Invalid('root not compound')
        self.string(); return self.tag(10)
def sha(b):return hashlib.sha256(b).hexdigest()
def decompress_limited(data,mode):
    if mode==3:
        if len(data)>MAX_NBT:raise Invalid('uncompressed NBT limit')
        return data
    if mode not in (1,2):raise Invalid('unsupported compression '+str(mode)+'; must decode independently, never count as empty')
    obj=zlib.decompressobj(31 if mode==1 else 15); out=obj.decompress(data,MAX_NBT+1)
    if len(out)>MAX_NBT or obj.unconsumed_tail or not obj.eof:raise Invalid('oversized/incomplete compression')
    if obj.unused_data:raise Invalid('unexpected bytes after compressed payload')
    return out
def region_chunk(region_dir,cx,cz,legacy):
    ext='mcr' if legacy else 'mca'; rx,rz=cx//32,cz//32; p=region_dir/f'r.{rx}.{rz}.{ext}'
    idx=(cx%32)+32*(cz%32)
    if not p.is_file():raise Invalid('region missing')
    before=p.stat()
    with p.open('rb') as f:
        h=f.read(8192)
        if len(h)!=8192:raise Invalid('truncated region header')
        loc=h[4*idx:4*idx+4];sector=int.from_bytes(loc[:3],'big');ns=loc[3]
        if not sector or not ns:raise Invalid('chunk absent in location table')
        if sector<2 or (sector+ns)*4096>before.st_size:raise Invalid('chunk sector bounds invalid')
        f.seek(sector*4096);length_raw=f.read(4)
        if len(length_raw)!=4:raise Invalid('length missing')
        size=int.from_bytes(length_raw,'big');mode=f.read(1)
        if len(mode)!=1 or not 1<=size<=ns*4096-4:raise Invalid('chunk record bounds invalid')
        mode=mode[0]; b=f.read(size-1)
        if len(b)!=size-1:raise Invalid('chunk payload truncated')
    same=lambda a,b:(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
    if not same(p.stat(),before):raise Invalid('region changed while reading')
    with p.open('rb') as capture:region_hash=hashlib.file_digest(capture,'sha256').hexdigest()
    if not same(p.stat(),before):raise Invalid('region changed during hashing')
    if mode&128:raise Invalid('external chunk stream unsupported; not empty')
    raw=decompress_limited(b,mode);root=NBT(raw).read()
    return root,{'file':p.name,'region_sha256':region_hash,'region_mtime_ns':before.st_mtime_ns,'chunk_nbt_sha256':sha(raw),'compressed_payload_sha256':sha(b),'compression_id':mode,'sector':sector,'sector_count':ns,'timestamp':int.from_bytes(h[4096+4*idx:4100+4*idx],'big')}
def unpack_section(section,include_properties=False):
    bs=section.get('block_states')
    if not isinstance(bs,dict):raise Invalid('section block_states missing')
    palette=bs.get('palette')
    if not isinstance(palette,list) or not 1<=len(palette)<=4096:raise Invalid('palette missing/invalid')
    names=[]
    for p in palette:
        # Actual 26.3-pre2 native SerializableChunkData emits compact registry IDs as strings.
        # Legacy palettes remain supported; unknown modern encodings fail closed.
        name=None; props={}
        if isinstance(p,str):name=p
        elif isinstance(p,dict):
            # The native NBT heterogenous-list codec wraps scalar elements in {'': value}.
            if set(p)=={''}:name=p['']
            elif set(p) in ({'id'},{'id','properties'}):name=p['id'];props=p.get('properties',{})
            elif set(p) in ({'Name'},{'Name','Properties'}):name=p['Name'];props=p.get('Properties',{})
        if not isinstance(props,dict) or any(not isinstance(k,str) or not isinstance(v,str) or not k or not v for k,v in props.items()):raise Invalid('invalid block state properties')
        if not isinstance(name,str) or not re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+',name):raise Invalid('palette state has no valid registry Name')
        names.append((name,tuple(sorted(props.items()))) if include_properties else name)
    if len(names)==1:
        if 'data' in bs and bs['data'] not in ([],None):raise Invalid('singleton state unexpectedly encoded')
        return [names[0]]*4096
    bits=max(4,(len(names)-1).bit_length());per=64//bits; longs=bs.get('data')
    if not isinstance(longs,list) or len(longs)!=math.ceil(4096/per):raise Invalid('unexpected compact palette size/layout')
    mask=(1<<bits)-1;out=[]
    for i in range(4096):
        j=(longs[i//per]>>((i%per)*bits))&mask
        if j>=len(names):raise Invalid('palette index out of bounds')
        out.append(names[j])
    return out
def measure_modern(root,cx,cz,dimension,data_version):
    if root.get('xPos')!=cx or root.get('zPos')!=cz:raise Invalid('chunk coordinate mismatch')
    if root.get('DataVersion')!=data_version:raise Invalid('DataVersion differs from exact client/server build')
    if root.get('Status') not in ('full','minecraft:full'):raise Invalid('chunk generation Status not FULL')
    mn,h=MODERN_DIMENSIONS[dimension];expected=set(range(mn//16,(mn+h)//16));secs=root.get('sections')
    if not isinstance(secs,list):raise Invalid('sections missing')
    by={}
    for s in secs:
        if not isinstance(s,dict) or not isinstance(s.get('Y'),int):raise Invalid('invalid section header')
        y=s['Y']
        if y in by:raise Invalid('duplicate section y')
        if y in expected:
            by[y]=unpack_section(s)
        elif 'block_states' in s:
            # Out-of-build vertical sections may be lighting-only; unexpected block states outside declared range are disqualifying.
            vals=unpack_section(s)
            if any(n not in AIR for n in vals):raise Invalid('non-air beyond declared build limits')
    if set(by)!=expected:raise Invalid('not all native declared-height sections have block-state evidence')
    total=collections.Counter();levels=[];columns=[0]*256;surfaces=[None]*256
    for sy,vals in sorted(by.items()):
        for ly in range(16):
            layer=vals[ly*256:(ly+1)*256];counts=collections.Counter(layer);total.update(counts)
            nonair=sum(n for k,n in counts.items() if k not in AIR);nonfluid=sum(n for k,n in counts.items() if k not in AIR|FLUID)
            levels.append({'y':sy*16+ly,'non_air':nonair,'non_air_nonfluid':nonfluid,'fluid':nonair-nonfluid})
            for i,n in enumerate(layer):
                if n not in AIR|FLUID:columns[i]+=1;surfaces[i]=sy*16+ly
    assert sum(total.values())==16*16*h
    return stats(total,levels,columns,surfaces,mn,h,root['Status'])
def measure_beta(root,cx,cz):
    q=root.get('Level')
    if not isinstance(q,dict) or q.get('xPos')!=cx or q.get('zPos')!=cz:raise Invalid('beta chunk coordinate mismatch')
    if q.get('TerrainPopulated')!=1:raise Invalid('beta TerrainPopulated not true; not complete evidence')
    b=q.get('Blocks')
    if not isinstance(b,bytes) or len(b)!=32768:raise Invalid('beta 16x16x128 Blocks array invalid')
    total=collections.Counter();levels=[];columns=[0]*256;surfaces=[None]*256
    for y in range(128):
        c=collections.Counter()
        for x in range(16):
            for z in range(16):
                block=b[(x*16+z)*128+y];n='minecraft:air' if block==0 else ('minecraft:water' if block in (8,9) else ('minecraft:lava' if block in (10,11) else 'legacy_id:'+str(block)))
                c[n]+=1
                if n not in AIR|FLUID:columns[z*16+x]+=1;surfaces[z*16+x]=y
        total.update(c);nonair=sum(n for k,n in c.items() if k not in AIR);nonfluid=sum(n for k,n in c.items() if k not in AIR|FLUID)
        levels.append({'y':y,'non_air':nonair,'non_air_nonfluid':nonfluid,'fluid':nonair-nonfluid})
    assert sum(total.values())==32768
    return stats(total,levels,columns,surfaces,0,128,'TerrainPopulated=1')
def stats(total,levels,columns,surfaces,mn,h,status):
    occupied=sum(n for k,n in total.items() if k not in AIR); nonfluid=sum(n for k,n in total.items() if k not in AIR|FLUID)
    return {'generation_status':status,'min_y':mn,'height':h,'block_count':sum(total.values()),'non_air':occupied,'non_air_nonfluid':nonfluid,'fluids':occupied-nonfluid,'columns_nonfluid_present':sum(n>0 for n in columns),'column_nonfluid_heights_z16x':columns,'column_top_nonfluid_y_z16x':surfaces,'by_block_count':dict(total.most_common()),'levels':levels,'occupancy_interpretation':'ALL_AIR_MEASURED' if not occupied else ('FLUID_ONLY_MEASURED' if not nonfluid else 'BLOCKS_PRESENT_MEASURED')}
def audit(world,build,dim,x,z,radius,data_version):
    legacy=build=='b1.7.3';world=world.resolve()
    if not world.is_dir() or not (world/'level.dat').is_file():raise Invalid('missing isolated native save/level.dat')
    if legacy:
        reg=world/('region' if dim=='overworld' else 'DIM-1/region')
        if dim=='the_end':raise Invalid('Beta 1.7.3 has no End dimension')
    else:reg=world/'dimensions'/'minecraft'/dim/'region'
    result=[];ocx,ocz=x//16,z//16
    for cx in range(ocx-radius,ocx+radius+1):
      for cz in range(ocz-radius,ocz+radius+1):
        row={'chunk_x':cx,'chunk_z':cz}
        try:
            r,receipt=region_chunk(reg,cx,cz,legacy)
            row.update(receipt=receipt,status='NATIVE_SAVED_CHUNK_MEASURED',measurement=(measure_beta(r,cx,cz) if legacy else measure_modern(r,cx,cz,dim,data_version)))
        except (Invalid,OSError,ValueError,KeyError,IndexError) as e:row.update(status='UNKNOWN_INCOMPLETE_EVIDENCE',error=str(e))
        result.append(row)
    return {'scope':'read-only saved chunk occupancy; not visibility, wall shape, collision, or universal infinity proof', 'build':build,'dimension':dim,'expected_data_version':data_version,'requested_block_coordinates':[x,z],'sample_radius_chunks':radius,'level_dat_sha256':hashlib.file_digest((world/'level.dat').open('rb'),'sha256').hexdigest(),'total_chunks':len(result),'complete_chunks':sum(r['status']=='NATIVE_SAVED_CHUNK_MEASURED' for r in result),'geometry_status':'NOT_CLASSIFIED_HUMAN_NATIVE_SHOT_REQUIRED','results':result}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--world',type=P,required=True);p.add_argument('--build',choices=('b1.7.3','26.3-pre-2'),required=True);p.add_argument('--dimension',choices=tuple(MODERN_DIMENSIONS),required=True);p.add_argument('--x',type=int,required=True);p.add_argument('--z',type=int,required=True);p.add_argument('--radius',type=int,choices=range(0,5),default=1);p.add_argument('--native-save-closed',action='store_true');p.add_argument('--output',type=P,required=True)
    a=p.parse_args();
    if not a.native_save_closed:p.error('confirm game cleanly exited, closed fresh save only')
    if a.output.exists():p.error('new evidence path required, never overwrite')
    if a.output.resolve().is_relative_to(a.world.resolve()):p.error('output must be outside world')
    q=audit(a.world,a.build,a.dimension,a.x,a.z,a.radius,5018 if a.build=='26.3-pre-2' else None);a.output.write_text(json.dumps(q,indent=2)+'\n');print('MEASURED',q['complete_chunks'],'/',q['total_chunks'],a.output);sys.exit(0 if q['complete_chunks']==q['total_chunks'] else 2)
