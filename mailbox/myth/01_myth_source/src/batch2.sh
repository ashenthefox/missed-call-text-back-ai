cd /home/claude/myth
echo "b.clearControlStates()" > srv/mein
echo "== 11"; echo "trace(['Nobody'],3000,100000); setTimeout(()=>fight(['Nobody'],90000),4500)" > srv/mein; bash src/sc.sh 11 104
echo "== 12"; echo "setTimeout(()=>{walk([[-617,69]]);},2500); setTimeout(()=>{b.clearControlStates(); b.lookAt(b.entity.position.offset(1,0.2,2),true); const m=b.inventory.items().find(i=>i.name=='mace'); b.tossStack(m).then(()=>L('TOSSED '+b.entity.position))},9000)" > srv/mein; bash src/sc.sh 12 24
echo "== 10"; echo "trace(['SableKnight','bricklayerr','Fenwickk','Halricc','Osmund77'],6000,80000)" > srv/mein; bash src/sc.sh 10 84; echo "near()" > srv/mein; sleep 1; tail -1 srv/me.log
grep "Can't keep up" srv/log.txt | tail -5
