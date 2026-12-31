#!/usr/bin/env python3
'''Validate underlying native geometry hashes and render original *data diagrams*, NOT footage or a game imitation.''' 
import pathlib,json,hashlib,collections
from PIL import Image,ImageDraw,ImageFont
D=pathlib.Path(__file__).resolve().parent
r=json.loads((D/'NATIVE_BETA_CHUNK_DIAGNOSTIC_RECEIPT.json').read_text()); rows=r['rows'];ix={(x['seed'],x['origin_block_x'],x['origin_block_z']):x for x in rows}
solids=lambda b:b not in (0,8,9,10,11)
color=lambda b:(16,23,35) if b==0 else (91,174,231) if b in (8,9) else (236,119,53) if b in (10,11) else (225,232,211)
fonts={'title':ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30),'small':ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18),'tiny':ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)}
raw={}
for k,q in ix.items():
 p=D/q['raw_relative_path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['raw_sha256'];raw[k]=b
xstarts=list(range(12550800,12550881,16));out=Image.new('RGB',(1300,1540),(11,16,24));draw=ImageDraw.Draw(out)
draw.text((36,26),'Historical Beta 1.7.3: exact native block cross-section',fill='#f3f5f2',font=fonts['title']);draw.text((36,70),'Two independent seeds • two z slices • contiguous native chunks • direct generator arrays, not gameplay footage',fill='#c7d2df',font=fonts['small'])
boxw=1152; scale=12; hscale=2
stats=[]
for idx, (seed,zslice) in enumerate(((42,0),(42,12),(1337,0),(1337,12))):
 ybase=122+idx*308;draw.text((36,ybase),f'Seed {seed} — z={zslice}',font=fonts['small'],fill='white');left=86;top=ybase+32
 x_axis=[]
 for x0 in xstarts:
  b=raw[(seed,x0,0)];offset=x0-xstarts[0]
  for lx in range(16):
   x=x0+lx;line=[b[(lx*16+zslice)*128+y] for y in range(128)]
   highs=[y for y,v in enumerate(line) if solids(v)]; maxy=max(highs,default=-1);x_axis.append({'x':x,'z':zslice,'solid_top_y':maxy,'solid_count':sum(solids(v) for v in line)})
   for y,v in enumerate(line):
    xpixel=left+(offset+lx)*scale;ypixel=top+(127-y)*hscale;draw.rectangle((xpixel,ypixel,xpixel+scale-1,ypixel+hscale-1),fill=color(v))
  if offset%16==0:draw.line((left+offset*scale,top,left+offset*scale,top+256),fill='#535e72',width=1)
  draw.text((left+offset*scale+4,top+262),str(x0),fill='#b0bac9',font=fonts['tiny'])
 draw.text((36,top),'127',fill='#92a3bb',font=fonts['tiny']);draw.text((45,top+240),'0',fill='#92a3bb',font=fonts['tiny'])
 high=[q['x'] for q in x_axis if q['solid_top_y']>=120]
 stats.append({'seed':seed,'z':zslice,'rows':x_axis,'first_sampled_top_ge120_in_span':min(high) if high else None,'note':'Threshold is a descriptive sampled-height indicator, not proof of universal wall boundary.'})
for i,(tone,name) in enumerate([((16,23,35),'air'),((91,174,231),'water'),((236,119,53),'lava'),((225,232,211),'other native blocks')]):
 x=40+i*260;draw.rectangle((x,1380,x+22,1402),fill=tone,outline='#708096');draw.text((x+31,1380),name,fill='white',font=fonts['small'])
draw.text((36,1435),'Not a live view. Actual generator bytes before neighbor decoration; exact axis, 128 vertical blocks.',fill='#cbd5e1',font=fonts['small'])
outdir=D/'derived_geometry';outdir.mkdir(exist_ok=True);out.save(outdir/'beta_native_onset_two_z_slices.png')
modern=json.loads((D/'NATIVE_BASE_COLUMN_DIAGNOSTIC_RECEIPT.json').read_text());g=collections.defaultdict(list)
for q in modern['rows']:g[(q['dimension'],q['x'],q['condition'])].append(q)
summary=[]
for (dim,x,condition),group in sorted(g.items()):
 assert len(group)==3
 summary.append({'dimension':dim,'x':x,'condition':condition,'transverse_z':sorted(q['z'] for q in group),'non_air_nonfluid':sum(q['non_air_nonfluid'] for q in group),'water_lava_total':sum(q['water']+q['lava'] for q in group),'columns_with_solid':sum(q['non_air_nonfluid']>0 for q in group),'native_base_column_count':3})
(D/'NATIVE_GEOMETRY_ANALYSIS_RECEIPT.json').write_text(json.dumps({'beta_cross_sections':stats,'modern_grouped_samples':summary,'beta_diagram_sha256':hashlib.file_digest((outdir/'beta_native_onset_two_z_slices.png').open('rb'),'sha256').hexdigest(),'scope':'Descriptive exact data diagram, no visual gameplay evidence. No interpolations between disjoint sample locations.'},indent=2)+'\n');print('geometry integrity',len(raw),'native chunks;',len(stats),'contiguous line diagrams;',len(summary),'modern groups')
