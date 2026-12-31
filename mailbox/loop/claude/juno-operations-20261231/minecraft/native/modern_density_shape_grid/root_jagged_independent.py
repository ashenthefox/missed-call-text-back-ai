import hashlib,json,struct,math,ctypes
from pathlib import Path
p=Path(__file__).resolve().parent
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
source=p/'NATIVE_JAGGED_NOISE_INTERMEDIATE_RECEIPT.json'
assert sha(source)=='e6f76ad9f6d8475e9994c2a2e066e31a0e7aad0052553bebd6410f3e6dd1599b'
def canon(f):
    out=[]
    for l in f.read_text().splitlines():
        a=l.split('[STDOUT]: ')[-1]
        if a.startswith(('META,','LAYER_META,','LAYER,','AXIS,','CASE,')) or a=='PASS':out.append(a)
    return out
a=canon(p/'jagged_noise.log'); b=canon(p/'jagged_noise_cold.log')
assert a==b and len(a)==808 and a[-1]=='PASS'
f=lambda x:ctypes.c_float(x).value
decode=lambda x:struct.unpack('>f',bytes.fromhex(x))[0]
double=lambda x:struct.unpack('>d',bytes.fromhex(x))[0]
encode=lambda x:struct.pack('>f',x).hex()
equal=lambda x,y:encode(x)==y or math.isnan(x) and math.isnan(decode(y))
meta={};layers={};axis={};cases={}
for line in a:
    parts=line.split(',')
    if parts[0]=='LAYER_META':
        _,i,_,frequency,amp=parts; meta[int(i)]=(double(frequency),decode(amp))
    elif parts[0]=='LAYER': 
        _,x,z,i,*values=parts; layers[int(x),int(z),int(i)]=values
    elif parts[0]=='AXIS': 
        _,x,z,i,j,*values=parts; axis[int(x),int(z),int(i),int(j)]=values
    elif parts[0]=='CASE':
        _,x,z,*values=parts; cases[int(x),int(z)]=values
assert (len(meta),len(layers),len(axis),len(cases))==(32,192,576,6)
bad=[]
for key,vals in axis.items():
    x,z,i,j=key;wrapped,offset,nativefloor,frac,fade=vals
    d=double(offset); n=min(2147483647,max(-2147483648,math.floor(d)))
    assert int(nativefloor)==n
    t=f(d-n); assert equal(t,frac)
    result=f(f(f(t*t)*t)*f(f(t*f(f(t*6)-15))+10))
    assert equal(result,fade)
    assert wrapped==layers[x,z,i][j]
    if not math.isfinite(result):bad.append({'case':[x,z],'layer':i,'axis':j,'offset':d,'floor':n,'fraction':t,'fade_bits':fade})
assert len(bad)==8 and all(r['axis']==2 and r['layer'] in (30,31) and r['floor']==-2147483648 and r['fade_bits']=='ff800000' for r in bad)
result=[]
for (x,z),v in cases.items():
    acc=f(0); changed=[]; assert len(set(v[3:]))==1
    for i in range(32):
        xx,yy,zz,sv,vol,sa,va=layers[x,z,i]
        freq,amp=meta[i]
        assert [double(xx),double(yy),double(zz)]==[x*1500*freq,0.0,z*1500*freq]
        assert sv==vol and sa==va
        sample=decode(sv);acc=f(acc+f(sample*amp))
        assert equal(acc,sa)
        if not math.isfinite(sample):changed.append([i,sv])
    assert equal(acc,v[3])
    assert [i for i,_ in changed]==([] if z==0 else [30,31])
    result.append({'case':[x,z],'native_bits':v[3],'nonfinite_constituents':changed})
out={'scope':'Independent stdlib float32 recast; verifies finite bits and NaN classification, exact native raw NaN bits across cold logs; not a universal terrain endpoint.', 'source_sha256':sha(source),'primary_log_sha256':sha(p/'jagged_noise.log'),'cold_log_sha256':sha(p/'jagged_noise_cold.log'),'canonical_rows_exact':len(a),'axes_recomputed':len(axis),'constituent_accumulations':len(layers),'nonfinite_fades':bad,'cases':result}
(p/'ROOT_JAGGED_INDEPENDENT_RECHECK.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
