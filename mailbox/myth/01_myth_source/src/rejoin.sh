cd /home/claude/myth/srv; for p in $(pgrep -f 'node ../src/me'); do kill $p; done; sleep 1; (node ../src/me.js > menode.txt 2>&1 &); sleep 8; tail -1 me.log
