"""Original selected native constituent comparison; first nonfinite operation reconstructed."""
from pathlib import Path
import json,hashlib,struct
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent;n=p.parent/'03_WORK/NATIVE_TECHNICAL/modern_lerp_axis_falsification';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=n/'NATIVE_LERP_AXIS_FALSIFICATION_RECEIPT.json';a=n/'ROOT_AXIS_LERP_FALSIFICATION_RECHECK.json';u=n/'ROOT_THREE_GRID_RESULT_UNION_RECEIPT.json';r=json.loads(s.read_text());q=json.loads(a.read_text());union=json.loads(u.read_text())
assert q['finite_fade_nonfinite_cases']==80 and q['universal_final_z_only_counterexamples']==80 and union['unique_coordinate_seed_layer_rows']==776
ops=q['first_reconstructed_operations'];mx=sum(v for k,v in ops.items()if k.startswith('X'));my=ops['Y0:subtraction'];assert (mx,my)==(78,2)
example=next(z for z in q['finite_case_rows']if(z['seed'],z['x'],z['z'],z['layer'])==(-98765,2850000,0,31))
f32=lambda h:struct.unpack('>f',bytes.fromhex(h))[0]
assert example['first_reconstructed_nonfinite_operation']=='Y0:subtraction' and f32(example['lower_bits'])<0 and f32(example['upper_bits'])>0
im=Image.new('RGB',(1920,1080),'#151d25');d=ImageDraw.Draw(im)
def t(x,y,v,k,b=False,c='#e6eef0'):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',k);bb=d.textbbox((x,y),v,font=f);assert bb[2]<=1920 and bb[3]<=1080,(v,bb);d.text((x,y),v,font=f,fill=c)
t(55,32,'The first overflow changes by axis',74,True)
t(55,132,'198 finite-fade exceptions / 776 distinct selected layers',48,c='#a9c6c9')
data=[('Z multiplication',118,'#83bcae'),('X multiplication',78,'#e3b46d'),('Y subtraction',2,'#e5a4a6')]
for i,(lab,v,c)in enumerate(data):
 y=260+i*150;t(55,y,lab,52,True);x=620;w=max(18,round(1150*v/118));d.rectangle((x,y,x+w,y+73),fill=c);t(x+w+14 if x+w+14<1750 else 1785,y+5,str(v),55,True)
t(55,755,'Two finite endpoints can overflow on subtraction.',56,True)
t(55,840,'−2.362×10³⁸  to  +1.968×10³⁸  →  +∞',54,c='#e5a4a6')
t(55,990,'Reconstructed operation; actual native helper matches.',47,c='#a9c6c9')
f=p/'MODERN_AXIS_LERP_FALSIFICATION_PHONE_1920x1080.png';g=p/'MODERN_AXIS_LERP_FALSIFICATION_PHONE_320x180.png'
im.save(f);im.resize((320,180),Image.Resampling.LANCZOS).save(g)
o={'native_receipt_sha256':sha(s),'root_receipt_sha256':sha(a),'union_receipt_sha256':sha(u),'case_example':example,'image_sha256':sha(f),'phone_sha256':sha(g),'scope':'Selected native source constituent operator contrast only, no live internal stack instrumentation, actual final density, world or client.'};(p/'MODERN_AXIS_LERP_FALSIFICATION_PHONE_RECEIPT.json').write_text(json.dumps(o,indent=2)+'\n');print(o['image_sha256'])
