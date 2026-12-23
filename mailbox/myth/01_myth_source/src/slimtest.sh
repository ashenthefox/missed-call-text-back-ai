cd /home/claude/myth; rm -rf srv/myth; cp -r "out/slim/MYTH Map Pack/1 - put in saves/Kingsfall SMP" srv/myth; bash src/up.sh | tail -1
N=120 python3 src/con.py <<'X'
gamerule random_tick_speed 0
forceload add -768 -192 -513 63
forceload add -512 -192 -257 63
forceload add -768 64 -513 319
forceload add -512 64 -257 319
X
for i in $(seq 50); do [ $(grep -c 'Marked 256' srv/log.txt) -ge 4 ] && break; sleep 4; done
N=120 python3 src/con.py <<'X'
sleep 5
execute if block -496 89 -40 air run say STAIR CLEAR
execute if block -588 4 -64 trial_spawner run say SPAWNER OK
save-all flush
sleep 10
X
grep -iE "exception|corrupt|relocat" srv/log.txt | grep -v trinkets | head -3
echo stop > srv/in; sleep 8; echo SLIMDONE
