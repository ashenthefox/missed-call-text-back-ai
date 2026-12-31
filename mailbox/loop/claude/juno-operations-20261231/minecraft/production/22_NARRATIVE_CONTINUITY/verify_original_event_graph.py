from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
def verify(data):
 assert len(data['films'])==3
 titles=['The Minecraft Farlands is Not Infinite','Beyond The Minecraft Farlands','Something is Wrong With My World']
 assert [f['title']for f in data['films']]==titles
 for f in data['films']:
  nodes={n['id']:n for n in f['nodes']};ids=list(nodes);assert len(ids)==len(f['nodes'])
  edges={tuple(x)for x in f['edges']};assert len(edges)==len(f['edges'])
  for a,b in edges:assert a in ids and b in ids and ids.index(a)<ids.index(b)
  end=f['resolution'];assert nodes[end]['function']=='payoff'
  children={i:set(b for a,b in edges if a==i)for i in ids}
  def reaches(a,b):
   stack=[a];seen=set()
   while stack:
    u=stack.pop()
    if u==b:return True
    if u not in seen:seen.add(u);stack.extend(children[u])
   return False
  for n in ids:
   if n==f['optional_next']:assert reaches(end,n)
   else:assert reaches(ids[0],n) and reaches(n,end)
  assert all('proof'in n and n['proof'] for n in nodes.values())
  if f['title'].startswith('Something'):
   assert nodes['W4']['proof'].startswith('authored_') and nodes['W5']['proof'].startswith('authored_')
  if f['title'].startswith('Beyond'):assert 'not_natural_eviction'in nodes['B5']['proof']
 return sum(len(f['nodes'])for f in data['films'])
if __name__=='__main__':
 p=P/'ORIGINAL_CAUSAL_EVENT_GRAPH.json';d=json.loads(p.read_text());n=verify(d)
 for a in ('orphan','reverse','false_stock','natural_eviction','changed_title'):
  x=json.loads(json.dumps(d))
  if a=='orphan':x['films'][0]['edges']=[e for e in x['films'][0]['edges']if e[0]!='F2']
  elif a=='reverse':x['films'][0]['edges'].append(['F8','F1'])
  elif a=='false_stock':x['films'][2]['nodes'][3]['proof']='native_data'
  elif a=='natural_eviction':x['films'][1]['nodes'][4]['proof']='native_data'
  else:x['films'][0]['title']='Alternate'
  try:verify(x)
  except AssertionError:continue
  raise AssertionError(a)
 print(json.dumps({'films':3,'nodes':n,'edge_count':sum(len(f['edges'])for f in d['films']),'negative_controls_rejected':5,'graph_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'Static editorial continuity only; no audience or actual footage claim.'}))
