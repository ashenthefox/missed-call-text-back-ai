#!/usr/bin/env python3
"""Exact raw voxel-face mesh and orthographic software raster. Diagnostic false colors; not game imagery."""
import pathlib,hashlib,json,collections,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=pathlib.Path(__file__).resolve().parent;D=P.parent/'beta_expanded_seed_sweep'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
receipt=D/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json';assert sha(receipt)=='1bb260a63bfff1b75a79618dda9450e357dc9759ca4547ccecb2be82db05b80d'
q=json.loads(receipt.read_text());index={(r['seed'],r['axis'],r['radius']):r for r in q['rows']}
configs=[('onset_x',987654321,'POS_X',list(range(784422,784429))),('onset_z',987654321,'POS_Z',list(range(784422,784429))),('far_tall',1,'POS_X',[785000]),('far_no_tall',1,'POS_X',[812500])]
# Mesh category 1 native solid material, 2 water, 3 lava, 0 air. Exact IDs retained separately.
CLASS=np.zeros(256,np.uint8); CLASS[1]=1
for k,v in q['native_id_material_flags'].items():
 id=int(k);solid=v.split(':')[1]=='true';fluid=v.split(':')[-1]=='true'
 CLASS[id]=1 if solid else 2 if id in (8,9) else 3 if id in (10,11) else 0
 assert solid or fluid
priority=np.array([0,3,1,2],np.uint8)
DIR=np.array([[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]],np.int16)
CORNERS=np.array([
 [[0,0,0],[0,0,1],[0,1,1],[0,1,0]],
 [[1,0,0],[1,1,0],[1,1,1],[1,0,1]],
 [[0,0,0],[1,0,0],[1,0,1],[0,0,1]],
 [[0,1,0],[0,1,1],[1,1,1],[1,1,0]],
 [[0,0,0],[0,1,0],[1,1,0],[1,0,0]],
 [[0,0,1],[1,0,1],[1,1,1],[0,1,1]]],np.int16)
BASE=np.array([[0,0,0],[214,186,139],[42,158,210],[242,103,51]],np.float64)
SHADE=np.array([.70,.91,.85,.66,.58,1.0])
PALETTE=np.rint(BASE[:,None,:]*SHADE[None,:,None]).astype(np.uint8)
def build(name,seed,axis,radii):
 raw=[];sources=[]
 for r in radii:
  meta=index[seed,axis,r];p=D/meta['raw_file'];assert sha(p)==meta['raw_sha256']
  a=np.fromfile(p,np.uint8).reshape(16,16,128)
  raw.append(a if axis=='POS_X' else a.transpose(1,0,2))
  sources.append({'relative_raw_path':meta['raw_file'],'sha256':meta['raw_sha256'],'chunk':[meta['cx'],meta['cz']]})
 arr=np.concatenate(raw,axis=0);cats=CLASS[arr];assert set(np.unique(arr))<={0,*map(int,q['native_id_material_flags'])}
 pad=np.pad(cats,1);nx,ny,nz=cats.shape
 cs=[];ds=[];ms=[];ks=[]
 for d,(dx,dy,dz) in enumerate(DIR):
  neigh=pad[1+dx:1+dx+nx,1+dy:1+dy+ny,1+dz:1+dz+nz]
  mask=(cats>0)&((neigh==0)|((neigh!=cats)&(priority[cats]>priority[neigh])))
  cells=np.argwhere(mask).astype(np.int16);mat=cats[mask];nb=neigh[mask]
  out=np.any((cells+DIR[d]<0)|(cells+DIR[d]>=np.array(cats.shape)),axis=1)
  kind=np.where(out,1,np.where(nb==0,2,3)).astype(np.uint8)
  cs.append(cells);ds.append(np.full(len(cells),d,np.uint8));ms.append(mat);ks.append(kind)
 cells=np.concatenate(cs);dirs=np.concatenate(ds);mats=np.concatenate(ms);kinds=np.concatenate(ks)
 faceCorners=cells[:,None,:]+CORNERS[dirs];verts,inv=np.unique(faceCorners.reshape(-1,3),axis=0,return_inverse=True);faces=inv.reshape(-1,4).astype(np.uint32)
 file=P/f'{name}_data.npz';np.savez_compressed(file,raw_ids=arr,categories=cats,vertices=verts,quads=faces,source_cell=cells,direction=dirs,category=mats,boundary_kind=kinds)
 top=np.where(cats==1,np.arange(128)[None,None,:],-1).max(axis=2);first=np.argwhere(top==127)
 firstWorld=radii[0]*16+int(first[:,0].min()) if len(first) else None
 meta={'name':name,'seed':seed,'axis':axis,'shape':list(arr.shape),'axis_origin':radii[0]*16,'axis_end_inclusive':radii[-1]*16+15,'transverse_range':[0,15],'sources':sources,'canonical_transform':'raw[x,z,y] unchanged for +X; transpose to [z,x,y] for +Z','native_raw_id_counts':{int(k):int(v) for k,v in zip(*np.unique(arr,return_counts=True))},'native_solid_count':int((cats==1).sum()),'native_water_count':int((cats==2).sum()),'native_lava_count':int((cats==3).sum()),'native_solid_top_min':int(top.min()),'native_solid_top_max':int(top.max()),'native_solid_top_mean':float(top.mean()),'native_columns_at127':int((top==127).sum()),'native_columns_ge120':int((top>=120).sum()),'first_ceiling_axis':firstWorld,'mesh_vertices':len(verts),'mesh_quads':len(faces),'boundary_kinds':{int(k):int(v) for k,v in zip(*np.unique(kinds,return_counts=True))},'data_file':file.name,'data_sha256':sha(file)}
 if len(first):
  a=int(first[:,0].min());t=int(first[first[:,0]==a,1].min());meta['first_local_ceiling_voxel']=[a,t,127]
 print(name,arr.shape,len(faces),meta['native_columns_at127'],firstWorld,flush=True)
 return meta
VIEW=np.array([.34,-1,.25]);VIEW/=np.linalg.norm(VIEW)
RIGHT=np.cross([0,0,1],VIEW);RIGHT/=np.linalg.norm(RIGHT)
UP=np.cross(VIEW,RIGHT);UP/=np.linalg.norm(UP)
def raster(meta,tag,width,height,zoom=False):
 data=np.load(P/meta['data_file']);verts=data['vertices'].astype(float);faces=data['quads'];mats=data['category'];dirs=data['direction']
 shape=meta['shape'];lo=96 if zoom else 0
 # Identical ortho camera and scale within each comparison type. Frame full crop bounding corners.
 corners=np.array(list(__import__('itertools').product((0,shape[0]),(0,shape[1]),(lo,shape[2]))),float)
 uu=corners@RIGHT;vv=corners@UP;center=np.array([(uu.min()+uu.max())/2,(vv.min()+vv.max())/2])
 scale=min((width-10)/(uu.max()-uu.min()),(height-10)/(vv.max()-vv.min()))
 screen=np.column_stack(((verts@RIGHT-center[0])*scale+width/2,(center[1]-verts@UP)*scale+height/2,verts@VIEW))
 zbuf=np.full((height,width),-np.inf,np.float32);ids=np.full((height,width),-1,np.int32)
 # Exact orthographic triangles; nearest projected face wins, no terrain interpolation.
 for fi,quad in enumerate(faces):
  if np.dot(DIR[dirs[fi]],VIEW)<=0:continue
  pts=screen[quad]
  for tri in (pts[[0,1,2]],pts[[0,2,3]]):
   ax,ay,az=tri[0];bx,by,bz=tri[1];cx,cy,cz=tri[2]
   den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
   if abs(den)<1e-12:continue
   x0=max(0,int(math.floor(tri[:,0].min())));x1=min(width,int(math.ceil(tri[:,0].max())))
   y0=max(0,int(math.floor(tri[:,1].min())));y1=min(height,int(math.ceil(tri[:,1].max())))
   if x0>=x1 or y0>=y1:continue
   xx=np.arange(x0,x1)[None,:]+.5;yy=np.arange(y0,y1)[:,None]+.5
   wa=((by-cy)*(xx-cx)+(cx-bx)*(yy-cy))/den
   wb=((cy-ay)*(xx-cx)+(ax-cx)*(yy-cy))/den;wc=1-wa-wb
   depth=wa*az+wb*bz+wc*cz;sub=zbuf[y0:y1,x0:x1];mask=(wa>=-1e-9)&(wb>=-1e-9)&(wc>=-1e-9)&(depth>sub+1e-6)
   sub[mask]=depth[mask];ids[y0:y1,x0:x1][mask]=fi
 rgba=np.zeros((height,width,4),np.uint8);visible=ids>=0;rgba[visible,:3]=PALETTE[mats[ids[visible]],dirs[ids[visible]]];rgba[visible,3]=255
 image=P/f'{tag}_raster.png';Image.fromarray(rgba,'RGBA').save(image)
 arr=P/f'{tag}_pixelmap.npz';np.savez_compressed(arr,face_id=ids,depth=zbuf,right=RIGHT,up=UP,view=VIEW,center=center,scale=np.array(scale),size=np.array([width,height]),palette=PALETTE)
 print(tag,width,height,int(visible.sum()),flush=True)
 return {'tag':tag,'mesh':meta['name'],'width':width,'height':height,'zoom_y_frame_min':lo,'camera_right':RIGHT.tolist(),'camera_up':UP.tolist(),'camera_view_to_observer':VIEW.tolist(),'screen_center':center.tolist(),'pixels_per_block':scale,'raster_file':image.name,'raster_sha256':sha(image),'pixelmap_file':arr.name,'pixelmap_sha256':sha(arr),'visible_face_pixels':int(visible.sum())}
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BG=(13,20,30);PANEL=(20,31,43);EDGE=(45,61,76);WHITE=(239,245,247);MUTED=(158,180,195);ACCENT=(110,214,221)
def font(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size)
def text(draw,xy,t,size=30,color=WHITE,bold=False):draw.text(xy,t,font=font(size,bold),fill=color)
def label(draw,xy,t,size=27,color=WHITE,bold=True):text(draw,xy,t,size,color,bold)
def composite(kind,pair,rasterBy):
 im=Image.new('RGB',(1920,1080),BG);dr=ImageDraw.Draw(im)
 title='Same seed, different axis onset' if kind=='onset' else 'Farther does not mean more ceiling'
 text(dr,(72,46),title,52,WHITE,True);text(dr,(74,110),'BETA 1.7.3  •  NATIVE RAW VOXEL GEOMETRY  •  NOT GAMEPLAY',25,ACCENT,True)
 for i,meta in enumerate(pair):
  x=64+i*910;y=172;dr.rounded_rectangle((x,y,x+882,994),radius=22,fill=PANEL,outline=EDGE,width=2)
  title2=(f"Seed {meta['seed']:,}  |  {meta['axis'].replace('POS_','+')} axis" if kind=='onset' else f"Seed 1  |  +X {meta['axis_origin']:,}")
  label(dr,(x+28,y+23),title2,30)
  if kind=='onset':
   caption=f"First sampled y127: {meta['first_ceiling_axis']:,}"
   label(dr,(x+28,y+68),caption,30,ACCENT)
   ras=rasterBy[meta['name']];px=x+100;py=y+125;im.paste(Image.open(P/ras['raster_file']),(px,py),Image.open(P/ras['raster_file']))
   # Anchor exact first known voxel top to a marker in orthographic projection.
   loc=np.array(meta['first_local_ceiling_voxel'],float)+[.5,.5,1]
   uu=loc@RIGHT;vv=loc@UP;cc=ras['screen_center'];scale=ras['pixels_per_block'];sx=px+(uu-cc[0])*scale+ras['width']/2;sy=py+(cc[1]-vv)*scale+ras['height']/2
   dr.ellipse((sx-6,sy-6,sx+6,sy+6),fill=ACCENT,outline=BG,width=2)
   text(dr,(x+28,y+756),f"112 × 16 × 128 blocks  |  {meta['native_columns_at127']:,} ceiling columns",25,MUTED)
  else:
   label(dr,(x+28,y+68),f"Max solid Y{meta['native_solid_top_max']}  •  {meta['native_columns_at127']} ceiling columns",30,ACCENT)
   full=rasterBy[meta['name']];zo=rasterBy[meta['name']+'_zoom'];px=x+28;py=y+126
   im.paste(Image.open(P/full['raster_file']),(px,py),Image.open(P/full['raster_file']))
   dr.rounded_rectangle((x+422,y+138,x+837,y+609),radius=12,outline=EDGE,width=2)
   text(dr,(x+446,y+158),'Y96–127 FRAMING',23,MUTED,True)
   im.paste(Image.open(P/zo['raster_file']),(x+447,y+194),Image.open(P/zo['raster_file']))
   text(dr,(x+448,y+576),'Same mesh, magnified',22,MUTED)
   text(dr,(x+28,y+756),'16 × 16 × 128 blocks  |  no terrain joined between samples',23,MUTED)
 dr=ImageDraw.Draw(im)
 text(dr,(76,1016),'SOLID',26,tuple(PALETTE[1,5]),True);text(dr,(240,1016),'WATER',26,tuple(PALETTE[2,5]),True);text(dr,(415,1016),'LAVA',26,tuple(PALETTE[3,5]),True)
 footer='Cut boundaries expose actual sampled voxels; 4-block first-ceiling difference is sample-specific.' if kind=='onset' else '440,000 blocks separate chunk origins. No interpolation. Y127 is a measured proxy.'
 text(dr,(560,1017),footer,22,MUTED)
 im.save(P/f'{kind}_1920x1080.png')
 # Dedicated phone layout: crop-free downscaled mesh except distant uses explicitly labeled top zoom.
 mob=Image.new('RGB',(960,540),BG);md=ImageDraw.Draw(mob)
 text(md,(24,15),'NATIVE VOXEL DATA  /  NOT GAMEPLAY',26,ACCENT,True)
 text(md,(24,51),'4-block onset difference' if kind=='onset' else '440,000 blocks apart',38,WHITE,True)
 for i,m in enumerate(pair):
  x=20+i*470;md.rounded_rectangle((x,105,x+450,487),radius=15,fill=PANEL,outline=EDGE,width=2)
  text(md,(x+14,115),('+'+m['axis'][-1]+f"  {m['first_ceiling_axis']:,}") if kind=='onset' else f"Y{m['native_solid_top_max']} max  |  {m['native_columns_at127']} ceiling",28,WHITE,True)
  rr=rasterBy[m['name'] if kind=='onset' else m['name']+'_zoom'];g=Image.open(P/rr['raster_file']);g.thumbnail((408,302),Image.Resampling.NEAREST)
  mob.paste(g,(x+(450-g.width)//2,156+(302-g.height)//2),g)
 text(md,(27,496),'SOLID',27,tuple(PALETTE[1,5]),True);text(md,(155,496),'WATER',27,tuple(PALETTE[2,5]),True);text(md,(310,496),'LAVA',27,tuple(PALETTE[3,5]),True)
 text(md,(455,497),'SAMPLED STRIPS' if kind=='onset' else 'TOP FRAME • Y96–127',25,MUTED,True)
 mob.resize((320,180),Image.Resampling.LANCZOS).save(P/f'{kind}_320x180.png')
def main():
 metas=[build(*c) for c in configs];ras=[]
 for m in metas:
  if m['name'].startswith('onset'):ras.append(raster(m,m['name'],680,630))
  else:
   ras.append(raster(m,m['name'],360,630))
   ras.append(raster(m,m['name']+'_zoom',350,365,True))
 by={r['tag']:r for r in ras};composite('onset',metas[:2],by);composite('distant',metas[2:],by)
 files=[P/f'{k}_{size}.png' for k in ('onset','distant') for size in ('1920x1080','320x180')]
 result={'scope':'Original exact historic Beta raw generator voxel diagnostics, false-color orthographic face mesh, no game imagery or client, raw data source frozen. Contiguous onset strips only; distinct distant chunks never connected. Visible cut faces are artificial crop boundaries.','parent_raw_receipt_sha256':sha(receipt),'source_sha256':sha(P/'build_geometry.py'),'meshes':metas,'rasters':ras,'visuals':[{'file':f.name,'sha256':sha(f),'size':list(Image.open(f).size)} for f in files]}
 (P/'GEOMETRY_BUILD_RECEIPT.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
