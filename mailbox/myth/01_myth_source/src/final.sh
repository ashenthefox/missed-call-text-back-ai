cd /home/claude/myth; for p in $(pgrep -f 'node ../src/me'); do kill $p; done; echo stop > srv/in; sleep 12; pkill -9 -f 'fabric[.]jar'; rm -rf srv/myth srv/me.log srv/vexbot_wander.json srv/vexbot_paths.json srv/vexbot_mocap; bash src/up.sh | tail -1
C="python3 src/con.py"
$C <<'X'
gamerule spawn_mobs false
gamerule random_tick_speed 0
gamerule advance_time false
gamerule advance_weather false
gamerule block_drops false
time set 1000
forceload add -768 -192 -513 63
forceload add -512 -192 -257 63
forceload add -768 64 -513 319
forceload add -512 64 -257 319
X
for i in $(seq 60); do [ $(grep -c 'Marked 256' srv/log.txt) -ge 4 ] && break; sleep 4; done
mkdir -p srv/myth/datapacks; cp -r pack srv/myth/datapacks/myth
$C <<'X'
place structure minecraft:trial_chambers -560 -30 -90
sleep 6
kill @e[type=!player]
save-all flush
sleep 10
X
echo stop > srv/in; sleep 14; pkill -9 -f 'fabric[.]jar'; bash src/up.sh | tail -1
$C <<'X'
gamerule max_command_sequence_length 1000000
gamerule max_block_modifications 2000000
function myth:build/everything
sleep 22
kill @e[type=item]
gamerule block_drops true
forceload remove all
save-all flush
sleep 12
X
grep -E "ERROR|Failed" srv/log.txt | head
