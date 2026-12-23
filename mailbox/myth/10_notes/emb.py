import json,numpy as np,torch,sys
from transformers import CLIPModel,CLIPProcessor; from PIL import Image
m=CLIPModel.from_pretrained('openai/clip-vit-base-patch32',use_safetensors=True).eval(); p=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32'); K=json.load(open('/home/claude/skins/keep.json')); N=torch.nn.functional.normalize; O=[]
with torch.no_grad():
    for i in range(0,len(K),64): x=p(images=[Image.open(f"/home/claude/skins/fr/{v['h']}.jpg").convert('RGB').resize((224,224)) for v in K[i:i+64]],return_tensors='pt'); O.append(N(m.visual_projection(m.vision_model(**x).pooler_output),dim=-1).numpy())
    q=json.load(open('/home/claude/skins/q.json')); t=p(text=['a minecraft skin of '+s for s in q.values()],return_tensors='pt',padding=True); Q=N(m.text_projection(m.text_model(**t).pooler_output),dim=-1).numpy()
np.save('/home/claude/skins/E.npy',np.vstack(O)); np.save('/home/claude/skins/Q.npy',Q); print('ok')
