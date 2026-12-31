"""Original actual initial fill solid count contrast. No actual world/client."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
p=Path(__file__).resolve().parent;n=p.parent/'03_WORK/NATIVE_TECHNICAL/modern_axis_higher_level_bridge';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=n/'NATIVE_AXIS_HIGHER_LEVEL_BRIDGE_RECEIPT.json';a=n/'ROOT_AXIS_HIGHER_LEVEL_RECHECK.json';r=json.loads(s.read_text());q=json.loads(a.read_text());assert q['source_receipt_sha256']==sha(s)
off={z['id']:z for z in r['runs']['off']['rows']};on=r['runs']['on_exact']['rows'];nine=[z for z in on if z['id']in q['selected_nonfinite_cases_zero_solid_initial_chunk']];other=[z for z in on if z['id']in q['finite_controls_exact_toggle_raw_arrays']]
assert len(nine)==9 and len(other)==3
no=[off[z['id']]['fill_chunk']['solid']for z in nine];assert min(no)==26586 and max(no)==40292
im=Image.new('RGB',(1920,1080),'#151d25');d=ImageDraw.Draw(im)
def t(x,y,v,k,b=False,c='#e6eef0'):
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',k);box=d.textbbox((x,y),v,font=f);assert box[2]<=1920 and box[3]<=1080,(v,box);d.text((x,y),v,font=f,fill=c)
t(55,32,'At 12 selected native anchors',76,True)
t(55,132,'Farlands toggle only / 16×16×384 initial fill',48,c='#a9c6c9')
t(55,260,'9 nonfinite constituents',62,True)
t(55,352,'ON',48,True,c='#e3b46d');t(230,340,'0 solid blocks',60,True,c='#e3b46d')
t(55,460,'OFF',48,True,c='#83bcae');t(230,448,'26,586–40,292 solid',60,True,c='#83bcae')
t(55,622,'3 finite controls',62,True)
t(55,710,'ON = OFF',52,True,c='#83bcae');t(420,700,'28,735 / 26,505 / 28,883 solid',55,True)
t(55,865,'Selected cases, not a universal rule.',59,True)
t(55,995,'Initial native fill only; air and fluids can remain.',45,c='#a9c6c9')
f=p/'MODERN_AXIS_HIGHER_LEVEL_BRIDGE_PHONE_1920x1080.png';g=p/'MODERN_AXIS_HIGHER_LEVEL_BRIDGE_PHONE_320x180.png'
im.save(f);im.resize((320,180),Image.Resampling.LANCZOS).save(g)
o={'source_receipt_sha256':sha(s),'root_independent_sha256':sha(a),'selected_nonfinite_on_solid_counts':[z['fill_chunk'].get('solid',0)for z in nine],'selected_nonfinite_off_solid_counts':no,'finite_control_solid_counts':[z['fill_chunk']['solid']for z in other],'image_sha256':sha(f),'phone_sha256':sha(g),'scope':'Actual isolated initial fill counts, selected paired cases only, no full world or client.'};(p/'MODERN_AXIS_HIGHER_LEVEL_BRIDGE_PHONE_RECEIPT.json').write_text(json.dumps(o,indent=2)+'\n');print(o['image_sha256'])
