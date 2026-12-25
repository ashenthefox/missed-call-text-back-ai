from loot_probe import LootProbe,configure,item_rows
from pathlib import Path
import ast,argparse
parser=argparse.ArgumentParser()
parser.add_argument("--candidate-script",required=True,type=Path)
parser.add_argument("--original-options",required=True,type=Path)
parser.add_argument("--candidate-options",required=True,type=Path)
args=parser.parse_args()
def state(items=(),snd=()):return {'e':items,'snd':snd}
def item(i,name,x=0):return [i,'item:'+name,'item',x,0,0]
def hero(*names):return {'inv':[[i,n,1] for i,n in enumerate(names)]}
base=item(1,'iron_sword')
p=LootProbe('iron');p.update(0,state([base]),hero('diamond_sword'),[0,0,0],False)
for f in range(1,33):p.update(f,state([base,item(2,'iron_sword'),item(3,'golden_apple'),item(4,'iron_boots',10)]),hero('diamond_sword'),[0,0,0],True)
r=p.result(); assert r['native_items'][0]['item']=='item:iron_sword' and len(r['native_items'])==1 and r['span_ge_30frames'] and not r['confirmed_pickup'];print('01 baseline, expected item, distance, continuous hold PASS',r)
p.update(33,state([],['33 entity.item.pickup']),hero('diamond_sword','iron_sword'),[0,0,0],True)
assert p.result()['confirmed_pickup']==['iron_sword'];print('02 native item + inventory gain + sound PASS')
q=LootProbe('iron');q.update(0,state(),hero(),[0,0,0],False);q.update(1,state([],['1 entity.item.pickup']),hero('iron_sword'),[0,0,0],True)
assert q.result()['confirmed_pickup']==[];print('03 unobserved pickup not claimed PASS')
q=LootProbe('iron');q.update(0,state(),hero(),[0,0,0],False);q.update(1,state([item(8,'iron_helmet')]),hero(),[0,0,0],True);q.update(32,state([item(8,'iron_helmet')]),hero(),[0,0,0],True)
assert not q.result()['span_ge_30frames'];print('04 intermittent appearances not called 1s hold PASS')
cmd=[]
def C(s):cmd.append(s);return 'confirmed false' if s.startswith('gamerule') else 'bot setting staged'
assert configure(C)['keep_inventory'] is False and cmd[-1].endswith('on');assert configure(C,'off')['botleaveondeath_requested']=='off';print('05 controlled rule/leave variants PASS')
try:configure(lambda s:'unknown')
except RuntimeError:print('06 unconfirmed gamerule fails PASS')
else:raise AssertionError('unconfirmed gamerule')
ast.parse(args.candidate_script.read_text())
old=args.original_options.read_text().splitlines()
new=args.candidate_options.read_text().splitlines()
assert [(a,b) for a,b in zip(old,new) if a!=b]==[('renderDistance:5','renderDistance:9'),('simulationDistance:5','simulationDistance:6')] and len(old)==len(new)
print('07 candidate AST and exact two options changes PASS')
