import json,os
D='/home/claude/myth/pack'; F=f'{D}/data/myth/function'; os.makedirs(F+'/build',exist_ok=True)
json.dump({"pack":{"description":"MYTH director - AshenTheFox","min_format":[94,1],"max_format":[94,1],"pack_format":94}},open(D+'/pack.mcmeta','w'))
pcs=json.load(open('/home/claude/myth/src/pieces.json'))
open(F+'/build/all.mcfunction','w').write('\n'.join(f'place template myth:{n} {x} {y} {z}' for n,x,y,z in pcs)+'\n')
# resettable sets by box
S=dict(town=(-534,14,-430,118),castle=(-520,-66,-444,14),arena=(-460,65,-396,129),fall=(-664,54,-606,78),hut=(-636,24,-592,50))
for k,(a,b,c,d) in S.items():
    open(F+f'/build/{k}.mcfunction','w').write('\n'.join(f'place template myth:{n} {x} {y} {z}' for n,x,y,z in pcs if x<=c and x+47>=a and z<=d and z+47>=b)+'\n')
