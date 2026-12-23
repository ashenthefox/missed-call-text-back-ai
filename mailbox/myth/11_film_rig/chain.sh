cd /home/claude/film; while pgrep -f "shoot.py 1 6" >/dev/null; do sleep 0.3; done; python3 shoot.py 7 13 > shoot2.log 2>&1
