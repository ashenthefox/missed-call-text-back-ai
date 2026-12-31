#!/usr/bin/env python3
"""Phone-first full HD composition from frozen high-resolution native face rasters."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import hashlib,json
P=Path(__file__).resolve().parent; G=P.parent/'beta_geometric_comparisons'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
parents={'GEOMETRY_BUILD_RECEIPT.json':'97b2c35dcafbe0114e918168ba76e2d00da606ca78a3987365a5864df455d84f','GEOMETRY_INDEPENDENT_VERIFICATION_RECEIPT.json':'a8348c9379ba3b7cf2c1160dbff6936c74a3866c4c64eff6588419b0e96bc324'}
for file,h in parents.items(): assert sha(G/file)==h
q=json.loads((G/'GEOMETRY_BUILD_RECEIPT.json').read_text()); meshes={r['name']:r for r in q['meshes']}; rasters={r['tag']:r for r in q['rasters']}
BG=(13,20,30); PANEL=(20,31,43); EDGE=(45,61,76); WHITE=(239,245,247); MUTED=(158,180,195); ACCENT=(110,214,221)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def put(dr,x,y,t,size=60,color=WHITE,align='left'):
 f=ImageFont.truetype(font,size); bbox=dr.textbbox((0,0),t,font=f); w=bbox[2]-bbox[0]
 if align=='center':x-=w//2
 assert x>=0 and x+w<1920 and y>=0 and y+bbox[3]<1080,(t,x,w,y)
 dr.text((x,y),t,font=f,fill=color);return [x,y,x+w,y+bbox[3]]
def load(tag):
 r=rasters[tag];m=meshes[r['mesh']]
 for name,h in [(r['raster_file'],r['raster_sha256']),(r['pixelmap_file'],r['pixelmap_sha256']),(m['data_file'],m['data_sha256'])]: assert sha(G/name)==h
 im=Image.open(G/r['raster_file']).convert('RGBA'); pix=np.asarray(im); faces=np.load(G/r['pixelmap_file']); data=np.load(G/m['data_file']); ids=faces['face_id']; yes=ids>=0
 assert np.array_equal(pix[:,:,3],np.where(yes,255,0))
 assert np.array_equal(pix[yes,:3],faces['palette'][data['category'][ids[yes]],data['direction'][ids[yes]]])
 return r,m,im,int(yes.sum())
def compose(kind):
 onset=kind=='onset'
 im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
 text_boxes=[]
 def write(*a,**kw): text_boxes.append({'text':a[2],'font_size':kw.get('size',60),'box':put(d,*a,**kw)})
 write(54,16,'BETA 1.7.3  /  NATIVE VOXEL DATA  /  NOT GAMEPLAY',size=49,color=ACCENT)
 write(54,82,'First sampled Y127: 4 blocks apart' if onset else '440,000 blocks apart',size=76)
 write(54,177,'Same seed: 987654321  •  7 chunks per axis' if onset else 'Same seed: 1  •  +X axis  •  top frame Y96–127',size=55,color=MUTED)
 allr=[]
 tags=['onset_x','onset_z'] if onset else ['far_tall_zoom','far_no_tall_zoom']
 for i,tag in enumerate(tags):
  r,m,g,visible=load(tag); x=48+i*930
  d.rounded_rectangle((x,260,x+894,945),radius=20,fill=PANEL,outline=EDGE,width=3)
  write(x+447,273,('+'+m['axis'][-1]+'  '+f"{m['first_ceiling_axis']:,}") if onset else f"+X {m['axis_origin']:,}",size=68,align='center')
  write(x+447,348,(f"{m['native_columns_at127']} ceiling columns") if onset else f"Max Y{m['native_solid_top_max']}  •  {m['native_columns_at127']} at Y127",size=52,color=ACCENT,align='center')
  # Use source rasters, not prior phone or composite. Isotropic nearest-neighbor only.
  box=(850,520); w,h=g.size; s=min(box[0]/w,box[1]/h); target=(round(w*s),round(h*s)); resized=g.resize(target,Image.Resampling.NEAREST)
  px=x+(894-target[0])//2;py=410+(520-target[1])//2
  im.paste(resized,(px,py),resized)
  allr.append({'tag':tag,'raw_mesh_sha256':m['data_sha256'],'source_raster_sha256':r['raster_sha256'],'source_pixelmap_sha256':r['pixelmap_sha256'],'source_size':list(g.size),'target_size':list(target),'xy':[px,py],'source_visible_pixels':visible,'composition_visible_pixels':int((np.asarray(resized)[:,:,3]>0).sum()),'method':'isotropic nearest-neighbor'})
 write(54,961,'SOLID',size=56,color=(214,186,139));write(270,961,'WATER',size=56,color=(42,158,210));write(520,961,'LAVA',size=56,color=(242,103,51))
 write(735,966,'Sampled Y127 proxy; not universal onset' if onset else 'Separate chunks; no interpolation',size=49,color=MUTED)
 # Assert every visible source pixel survives composition verbatim, and no annotation overlays geometry.
 arr=np.asarray(im)
 for r in allr:
  source=Image.open(G/rasters[r['tag']]['raster_file']).convert('RGBA')
  dst=np.asarray(source.resize(tuple(r['target_size']),Image.Resampling.NEAREST))
  x,y=r['xy'];w,h=r['target_size'];mask=dst[:,:,3]>0
  assert np.array_equal(arr[y:y+h,x:x+w][mask],dst[mask,:3])
 full=P/f'{kind}_phonefirst_1920x1080.png';im.save(full)
 phone=P/f'{kind}_phonefirst_320x180.png';im.resize((320,180),Image.Resampling.LANCZOS).save(phone)
 assert np.array_equal(np.asarray(Image.open(phone)),np.asarray(Image.open(full).resize((320,180),Image.Resampling.LANCZOS)))
 return {'kind':kind,'full':{'file':full.name,'sha256':sha(full)},'phone':{'file':phone.name,'sha256':sha(phone),'method':'Lanczos exact 1/6 downsample from own full HD composition'},'sources':allr,'text_boxes':text_boxes}
res={'scope':'Native raw voxel geometry false-color explanatory images; not a gameplay screenshot, not a client; diagnostic first sampled y127 proxy and separate distant raw chunks. Cut surfaces are artificial sampled region boundaries. Frozen parents unchanged.','source_file':Path(__file__).name,'source_sha256':sha(Path(__file__)),'parent_receipts':parents,'outputs':[compose('onset'),compose('distant')]}
(P/'PHONEFIRST_GEOMETRY_RECEIPT.json').write_text(json.dumps(res,indent=2)+'\n')
