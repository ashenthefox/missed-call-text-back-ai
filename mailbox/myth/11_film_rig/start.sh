# (re)start the game and wait until it is in the world
cd /home/claude/film; pkill -9 -f "gameDir /home/claude/film/game"; while pgrep -f "gameDir /home/claude/film/game" >/dev/null; do sleep 0.5; done
sleep 4; QP="Kingsfall SMP" nohup bash run.sh > client.log 2>&1 &
cd /home/claude/film; timeout 300 python3 enter.py
