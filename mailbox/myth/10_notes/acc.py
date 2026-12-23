import json,urllib.request,time,base64,concurrent.futures as cf,os,sys
W="Mushroom Wizard Pirate Knight Baker Farmer Fisher Viking Ranger Druid Monk Miner Archer Butcher Tailor Jester Bard Blacksmith Scholar Sailor Captain Hermit Nomad Witch Warlock Sorcerer Goblin Orc Elf Dwarf Gnome Troll Ogre Badger Otter Beaver Moose Goose Panda Koala Penguin Turtle Raven Falcon Hawk Eagle Toad Newt Lizard Gecko Fern Moss Birch Willow Maple Acorn Pumpkin Turnip Potato Carrot Radish Beet Cabbage Lettuce Pickle Muffin Waffle Pancake Biscuit Crumpet Scone Pretzel Noodle Dumpling Taco Nacho Walnut Almond Pecan Clover Daisy Poppy Tulip Orchid Lavender Rosemary Basil Thyme Sage Juniper Hazel Ivy Ember Cinder Flint Copper Bronze Cobalt Marble Granite Quartz Topaz Onyx Opal Amber Jade Lantern Candle Compass Anchor Harbor Lighthouse Kettle Teapot Barrel Bucket Shovel Hammer Anvil Chisel Bandit Outlaw Rogue Squire Peasant Noble Duke Baron Count Bishop Chancellor Herald Page Scout Hunter Trapper Woodsman Lumberjack Shepherd Beekeeper Gardener Brewer Innkeeper Merchant Trader Peddler Courier Mason Carpenter Cobbler Weaver Potter Alchemist Astronomer Explorer Wanderer Traveler Adventurer Buccaneer Corsair Swashbuckler Musketeer Samurai Ronin Ninja Cowboy Sheriff Marshal Scarecrow Snowman Yeti Kraken Phoenix Griffin Hydra Minotaur Centaur Satyr Dryad Nymph Pixie Sprite Banshee Wraith".split()
UA={'User-Agent':'AshenTheFox-video/1.0','Content-Type':'application/json'}; P={}
if os.path.exists('acc.json'): P=json.load(open('acc.json'))
t=time.time()
for i in range(0,len(W),10):
    b=[w for w in W[i:i+10] if w.lower() not in P]
    if not b: continue
    for a in range(3):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.minecraftservices.com/minecraft/profile/lookup/bulk/byname',json.dumps(b).encode(),UA),timeout=15)); break
        except Exception as e: r=[]; print(str(e)[:80]); time.sleep(4)
    for x in r: P[x['name'].lower()]=dict(name=x['name'],id=x['id'])
    time.sleep(.6)
def sk(p):
    if p.get('h'): return
    for a in range(3):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://sessionserver.mojang.com/session/minecraft/profile/'+p['id'],headers=UA),timeout=12)); u=json.loads(base64.b64decode(j['properties'][0]['value']))['textures'].get('SKIN',{}).get('url')
            if u: p['h']=u.split('/')[-1]; open(f"acc/{p['name']}.png",'wb').write(urllib.request.urlopen(u.replace('http://','https://'),timeout=12).read())
            return
        except Exception as e: time.sleep(3 if '429' in str(e) else 1)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(sk,P.values()))
json.dump(P,open('acc.json','w')); print(len(W),'names',len(P),'accounts',sum('h' in p for p in P.values()),'skins',round(time.time()-t))
