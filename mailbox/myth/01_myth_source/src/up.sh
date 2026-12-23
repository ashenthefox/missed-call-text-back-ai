cd /home/claude/myth/srv; [ -p in ] || mkfifo in
(sleep 100000 > in &) 
(java -Xmx4500M -jar fabric.jar nogui < in > log.txt 2>&1 &)
for i in $(seq 90); do grep -q 'Done (' log.txt 2>/dev/null && break; sleep 1; done; sleep 2; grep -E 'Done|ERROR' log.txt | head
