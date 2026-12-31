from pathlib import Path
import json,hashlib,math,struct
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_INTERPOLATION_SUPPORT_RECEIPT.json';d=json.loads(s.read_text());assert sha(p/'NATIVE_DENSITY_SHAPE_GRID_RECEIPT.json')==d['parent_shape_receipt_sha256']
def f32(x):return struct.unpack('>f',struct.pack('>f',x))[0]
def lerp(t,a,b):return f32(a+f32(t*f32(b-a)))
count=0;total=0;finite_exact=0;nan_exact=0
for r in d['cases']:
 bins={}
 for k,v in r['files'].items():
  f=p/v['path'];b=f.read_bytes();assert len(b)==v['bytes'] and sha(f)==v['sha256'] and b==(p/'support_cold'/f.name).read_bytes()
  bins[k]=b;total+=len(b);count+=1
 nx,ny,nz=r['lattice_shape'];assert ny==49
 raw=struct.unpack('>'+str(nx*ny*nz)+'f',bins['lattice'])
 def a(i,j,k):return raw[(i*ny+j)*nz+k]
 ix=min(1,nx-1);iz=min(1,nz-1);out=[]
 for j in range(48):
  lo0=lerp(0,a(0,j,0),a(0,j,iz));up0=lerp(0,a(0,j+1,0),a(0,j+1,iz))
  lo1=lerp(0,a(ix,j,0),a(ix,j,iz));up1=lerp(0,a(ix,j+1,0),a(ix,j+1,iz))
  lo=lerp(0,lo0,lo1);up=lerp(0,up0,up1)
  inc=f32(f32(up-lo)*.125);val=f32(lo+f32(inc*0))
  for k in range(8):out.append(val);val=f32(val+inc)
 native=struct.unpack('>384I',bins['interpolated'])
 for value,bits in zip(out,native):
  got=struct.unpack('>I',struct.pack('>f',value))[0]
  if math.isnan(value):
   assert (bits&0x7f800000)==0x7f800000 and (bits&0x007fffff)!=0
   assert got==bits
   nan_exact+=1
  else:assert got==bits;finite_exact+=1
 assert sum(math.isnan(x)for x in out)==r['interpolated_nan_count']
 x0,y0,z0=r['support_origin'];cols={(x['x'],x['z']):x for x in r['columns']}
 for i in range(nx):
  for j in range(nz):
   ys=[y0+k*8 for k in range(ny)if math.isnan(a(i,k,j))]
   assert ys==cols[(x0+i*4,z0+j*4)]['support_nan_y']
 assert (nx==1 and not r['tag'].startswith('-3000000'))==(r['interpolated_nan_count']==0)
assert count==16 and total==15816 and finite_exact+nan_exact==8*384
o={'source_sha256':sha(s),'native_raw_and_cold_files_checked':count,'exact_bytes':total,'exact_finite_output_bits_reconstructed':finite_exact,'exact_NaN_output_bits_reconstructed':nan_exact,'controlled_support_cases':8,'scope':'Independent Python explicit float32 rounding and aligned zero-factor lerp reconstruct all pure native output bits. Native support x4 NaN causes anchor propagation in tested fixture. Upstream cause and actual client unproven.'}
(p/'ROOT_INTERPOLATION_SUPPORT_RECHECK.json').write_text(json.dumps(o,indent=2));print(o)
