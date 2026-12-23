cd /home/claude/myth; pkill -f me.js; echo 'save-all flush' > srv/in; sleep 6; echo stop > srv/in; for i in $(seq 40); do pgrep -f fabric.jar >/dev/null || break; sleep 1; done; pkill -f "sleep 100000"; pkill -9 -f fabric.jar; sleep 1
python3 - <<'P'
import glob,os
[os.remove(f) for f in glob.glob('/home/claude/myth/srv/myth/playerdata/*')]
P
bash src/up.sh | tail -3
rm -f srv/me.log; cd srv; [ -p mein ] || mkfifo mein; (sleep 100000 > mein &); (node ../src/me.js > menode.txt 2>&1 &); sleep 7; tail -2 me.log
