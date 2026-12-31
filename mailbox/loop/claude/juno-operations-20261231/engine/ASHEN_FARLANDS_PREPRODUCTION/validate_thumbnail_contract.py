"""Read-only thumbnail candidate structural gate; no actual creative quality claim."""
import hashlib,io,json
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
def check(candidate,root=P):
 assert candidate['release']=='HOLD' and candidate['title']=='The Minecraft Farlands is Not Infinite'
 assert candidate['type'] in ('authentic_native_frame','authentic_native_comparison','labeled_source_data_model')
 assert candidate['verified_native']=='missing' or candidate['verified_native']=='verified_in_separate_receipt'
 if candidate['type']=='labeled_source_data_model':assert candidate['label']=='data model, not gameplay' and candidate['public_ready'] is False
 if candidate['verified_native']=='missing':assert candidate['public_ready'] is False
 if candidate.get('asset'):
  f=(root/candidate['asset']).resolve();assert f.is_relative_to(root.resolve()) and f.is_file()
  b=f.read_bytes();assert hashlib.sha256(b).hexdigest()==candidate['sha256']
  with Image.open(io.BytesIO(b)) as im:
   im.verify()
  with Image.open(io.BytesIO(b))as im:
   w,h=im.size;assert w*9==h*16 and w>=1280 and h>=720
   return {'asset_shape':[w,h],'native_verified':candidate['verified_native'],'release':'HOLD','scope':'File integrity only, no perceptual or source authenticity certification.'}
 assert candidate['public_ready']is False
 return {'asset_missing':True,'release':'HOLD','scope':'Internal acquisition plan only.'}
if __name__=='__main__':
 baseline={'release':'HOLD','title':'The Minecraft Farlands is Not Infinite','type':'authentic_native_frame','verified_native':'missing','public_ready':False}
 assert check(baseline)['asset_missing']
 for delta in [{'release':'READY'},{'title':'The World Ends'},{'public_ready':True},{'type':'labeled_source_data_model','label':'actual gameplay'},{'asset':'../../not_a_thumbnail.png','sha256':'0'*64}]:
  try:check(dict(baseline,**delta))
  except AssertionError:continue
  raise AssertionError(delta)
 print(json.dumps({'structural_tests_passed':6,'negative_mutations_rejected':5,'native_thumbnail_missing':True,'release':'HOLD'}))
