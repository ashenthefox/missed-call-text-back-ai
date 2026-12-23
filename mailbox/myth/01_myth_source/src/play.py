import sys; sys.path.insert(0,'/home/claude/myth/src'); from tm import *
import datetime
GUARDS='Halricc xBrannoc Osmund77 WulfWasHere Dorrinn TheGrimsby Cadocc Tibaltt Kestrel99x Morwickk EdricPvPs Rookseyy Hollisgray BramTheThird Marrowbyy Ulricc Fennimor3 GlennOfTheGate Aldwynn RustyPike Corvinus_ Thaddeuss MileHighMax Brandtt LeofricIsHere Sir_Nugget Vexley Oswinn Beorhtt TallGarth WickedWill Harkness_ Dunstann Emerricc Percivull'.split()
def cnt(t):
    m=re.search(r'Count: (\d+)',r(f'execute if entity @a[tag={t}]')); x=r(f'execute if entity @a[tag={t}]'); return int(m.group(1)) if m else (1 if 'passed' in x else 0)
def head(s): print(f'== {s}  [{datetime.datetime.now():%H:%M:%S}] hp {hp()}',flush=True)
def st(i,t=60): return wait(lambda: sc('#st')==i,t,f'story moves to {i}')
def c2():
    head('2 vault'); go(-482,68,66,2,60); go(-482,68,22,2,60); go(-482,89,-10,2,60); go(-482,89,-34,2,60); go(-487,78,-48,2,90); wait(lambda: sc('#ph')==1,10,'vault scene'); st(3,40)
def c3():
    head('3 square'); go(-482,89,-10,2,90); go(-482,68,22,2,60); go(-470,68,50,2,60); go(-482,68,60,2,60); wait(lambda: sc('#ph')==1,15,'speech'); st(4,90)
def c4():
    head('4 chamber'); print(' got:'); js('inv()'); go(-510,68,66,2,90); go(-538,68,58,2,60); go(-543,68,30,2,60); go(-549,70,-50,2,90); go(-551,-4,-64,4,150); go(-564,-3,-64,2,60); wait(lambda: sc('#ph')==1,15,'pip talks'); wait(lambda: sc('#k')==1,60,'pip done'); js('inv()'); time.sleep(2); print('  pip',pos('notpip'),'me',pos()); go(-549,71,-52,2,150); st(5,20); print('  pip',pos('notpip'),'me',pos())
def c5(fight=True):
    head('5 hut'); go(-543,68,30,2,60); go(-538,68,60,2,60); print('  pip',pos('notpip'),'me',pos()); go(-560,68,66,2,60); go(-594,67,66,2,60); go(-608,68,38,1.5,60); print('  pip',pos('notpip'),'me',pos()); wait(lambda: sc('#ph')==1,15,'home'); js('wear()'); wait(lambda: sc('#fight')==1,120,'ambush starts'); h=log()
    n=len(h); js("fight(['Nobody'])"); wait(lambda: sc('#fight')==0 and sc('#t')>1500,110,'ambush ends'); js('stopFight()'); [print('   ',l) for l in log(n) if 'HP' in l or 'DEATH' in l]; print('  hp',hp()); st(6,60)
def c6():
    head('6 pit'); go(-594,67,66,2,60); go(-530,68,66,2,90); go(-482,68,66,2,60); go(-436,68,66,2,60); go(-430,65,72,2,60); print('  pip',pos('notpip'),'me',pos()); go(-428,65,97,2,60); wait(lambda: sc('#k')==1,60,'fight'); n=len(log()); js("fight(['Nobody'])"); wait(lambda: sc('#k')==2,190,'nobody dead'); js('stopFight()'); [print('   ',l) for l in log(n) if 'HP' in l or 'DEATH' in l]
    p=re.findall(r'(-?[\d.]+)d',r('execute as @e[tag=npos] run data get entity @s Pos')); print('  drop at',p); go(float(p[0]),float(p[1]),float(p[2]),1,20); wait(lambda: sc('#k')==3,30,'king'); js('inv()'); wait(lambda: sc('#k')==4,40,'run'); go(-430,65,72,2,30); go(-436,68,66,2,30); st(7,40)
def c7():
    head('7 outlaw'); go(-482,68,66,2,60); go(-526,68,66,2,60)
    for i in range(3):
        wait(lambda: sc('#fight')==1,60,f'patrol {i+1}'); n=len(log()); names=[x for x in GUARDS if 'passed' in r(f'execute if entity @a[name={x},tag=foe]')]; print('  ',names,[pos(x) for x in names],'me',pos()); js(f'fight({names})'); wait(lambda: sc('#k')>=2*i+2,150,'patrol dead'); js('stopFight()'); [print('   ',l) for l in log(n) if 'HP' in l or 'DEATH' in l or 'CHAT' in l][:0]; print('  hp',hp(),[l for l in log(n) if 'DEATH' in l],len([l for l in log(n) if 'HP' in l])); 
        for it in re.findall(r'-?[\d.]+d, -?[\d.]+d, -?[\d.]+d',r('execute as @e[type=item] run data get entity @s Pos'))[:9]:
            q=[float(x[:-1]) for x in it.split(', ')]; js(f'goTo({q[0]},{q[1]},{q[2]},0.6)'); time.sleep(1.6)
    st(8,40); js('inv()')
def c8():
    head('8 anvil'); go(-594,67,66,2,120); go(-608,68,38,1.5,60); wait(lambda: sc('#ph')==1,20,'pip at anvil'); print('  pip',pos('notpip')); st(9,130)
def c9():
    head('9 sunrise'); go(-530,68,66,2,120); go(-482,68,62,2,60); wait(lambda: sc('#ph')==1,20,'speech'); st(10,90)
def c10():
    head('10 log'); go(-482,68,54,2,20); wait(lambda: sc('#ph')==1,20,'oddly'); st(11,90)
def c11():
    head('11 siege'); go(-482,68,118,2,90); wait(lambda: sc('#k')==1,80,'follow me'); js('wear()'); js('inv()'); go(-482,68,66,2,60); go(-482,68,20,2,60); go(-482,79,2,2,30); wait(lambda: sc('#k')==2,20,'battle'); js('fight('+str('Halricc xBrannoc Osmund77 WulfWasHere Dorrinn TheGrimsby Cadocc Tibaltt Kestrel99x Morwickk EdricPvPs Rookseyy'.split())+')')
    for _ in range(60):
        time.sleep(4); print('  guards',cnt('guard'),'rebels',cnt('rebel'),'me',hp(),pos(),flush=True)
        if sc('#k')!=2: break
    js('stopFight()'); st(12,60)
if __name__=='__main__':
    for a in sys.argv[1:]: n=len(log()); globals()['c'+a](); [print('   ',l) for l in log(n) if any(k in l for k in('CHAT','PICK','= ','WEAR','DEATH','!'))]; sys.stdout.flush()
