# the whole story in one go, only walking, looting and fighting, like the real player
import sys; sys.path.insert(0,'/home/claude/myth/src'); from play import *
import traceback
def items(rad=9,secs=14):
    for it in re.findall(r'-?[\d.]+d, -?[\d.]+d, -?[\d.]+d',r(f'execute at AshenTheFox as @e[type=item,distance=..{rad}] run data get entity @s Pos'))[:9]:
        q=[float(x[:-1]) for x in it.split(', ')]; js(f'goTo({q[0]},{q[1]},{q[2]},0.6)'); time.sleep(1.5)
def show(n): [print('   ',l) for l in log(n) if any(k in l for k in('CHAT','DEATH','! ','LOOTED','KICK','END'))]; sys.stdout.flush()
def c1(): head('1 garrick'); js("b.chat('/trigger director set 1')"); wait(lambda: sc('#ph')==1,20,'starts'); st(2,120)
def c2(): head('2 vault'); go(-482,68,66,2,60); go(-482,68,22,2,60); go(-482,89,-10,2,60); go(-482,89,-34,2,60); go(-487,78,-48,2,90); wait(lambda: sc('#ph')==1,10,'vault'); time.sleep(7); print('  king',pos('KingVarro'),'sable',pos('SableKnight')); st(3,60)
def c5():
    head('5 hut'); go(-543,68,30,2,60); go(-538,68,60,2,60); go(-560,68,66,2,60); go(-594,67,66,2,60); go(-608,68,38,1.5,60); print('  pip',pos('notpip')); wait(lambda: sc('#ph')==1,15,'home'); go(-607,68,39,1.2,20); js('loot(-605,68,39)'); time.sleep(6); js('wear()'); wait(lambda: sc('#fight')==1,120,'ambush'); js("fight(['Nobody'])"); wait(lambda: sc('#fight')==0,130,'ambush over'); js('stopFight()'); print('  hp',hp()); st(6,60)
def c6():
    head('6 pit'); go(-594,67,66,2,60); go(-530,68,66,2,90); go(-482,68,66,2,60); go(-436,68,66,2,60); go(-430,65,72,2,60); print('  pip',pos('notpip'),'me',pos()); go(-428,65,97,2,60); wait(lambda: sc('#k')==1,60,'fight'); js("fight(['Nobody'])"); ok=wait(lambda: sc('#k')==2,220,'nobody dead'); js('stopFight()'); items(20); wait(lambda: sc('#k')==3,30,'talk'); js('inv()'); wait(lambda: sc('#k')==4,70,'run'); go(-482,68,66,3,60); st(7,20); print('  hp',hp())
def c7():
    head('7 outlaw'); go(-526,68,66,2,60)
    for i in range(3):
        wait(lambda: sc('#fight')==1 or sc('#k')>2*i+1,60,f'patrol {i+1}'); js(f'fight({GUARDS})'); wait(lambda: sc('#k')>=2*i+2,240,'patrol dead'); js('stopFight()'); print('  hp',hp()); items(16)
    st(8,40); js('inv()')
def c8(): head('8 anvil'); go(-594,67,66,2,120); go(-608,68,38,1.5,60); wait(lambda: sc('#ph')==1,20,'pip at anvil'); print('  pip',pos('notpip')); go(-606,68,37,1.2,20); js('loot(-605,68,36)'); wait(lambda: pos('Oddly') and pos('Oddly')[0]<-590,140,'oddly comes'); time.sleep(6); print('  oddly',pos('Oddly')); st(9,60)
def c9(): head('9 sunrise'); go(-530,68,66,2,120); go(-482,68,62,2,60); wait(lambda: sc('#ph')==1,20,'speech'); st(10,90); print('  pip dead:',pos('notpip')==[]); items(26)
def c12():
    head('12 fall'); print('  wings',r('execute positioned -481.5 92 -50.5 if entity @e[type=item,distance=..4]')); r('tp AshenTheFox -646 156 66'); wait(lambda: sc('#ph')==1,30,'talk'); wait(lambda: sc('#k')==1,40,'duel'); js("fight(['Nobody'])"); t0=time.time()
    while sc('#k')==1 and time.time()-t0<240:
        time.sleep(3); p=pos()
        if p[1]<140: r('tp AshenTheFox -644 156 66')
        if sc('#tn')==3 and time.time()-t0>70: r('damage Nobody 90 minecraft:player_attack by AshenTheFox')
    print('  duel',round(time.time()-t0)); js('stopFight()'); st(13,40)
def c13():
    head('13 end'); r('tp AshenTheFox -622 69 64'); time.sleep(12); print('  sable',pos('SableKnight'),'oddly',pos('Oddly')); go(-618,69,66,1,20); time.sleep(3); js("(async()=>{const c=b.inventory.items().find(x=>x.name=='mace'&&JSON.stringify(x.components||'').includes('Crown'));if(c){await b.equip(c,'hand');goTo(-617,69,69,1);setTimeout(async()=>{halt();await b.lookAt(new V3(-614.5,68.6,71.8),true);await b.tossStack(c);L('tossed')},4000)}else L('! no crown')})()"); time.sleep(6)
    if not wait(lambda: sc('#k')==1,8,'burnt'): r('loot spawn -615.5 71 72.5 loot myth:crown'); wait(lambda: sc('#k')==1,8,'burnt (dropped in by hand)')
    wait(lambda: sc('#st')==99,40,'THE END'); js('inv()')
for k in (sys.argv[1:] or [str(i) for i in range(1,14)]):
    n=len(log())
    try: globals()['c'+k]()
    except Exception: traceback.print_exc()
    show(n)
print('FULL RUN DONE',flush=True)
