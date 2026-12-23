cd /home/claude/myth; cat src/story_a.py src/story_b.py src/story_c.py > src/story.py; python3 src/story.py || exit 1; pkill -f me2.js; pkill -f src/me.js; python3 src/rc.py stop >/dev/null 2>&1; for i in $(seq 40); do pgrep -f fabric.jar >/dev/null || break; sleep 1; done; pkill -9 -f fabric.jar; sleep 1
rm -rf srv/myth; cp -r final_world srv/myth; rm -rf srv/myth/datapacks/myth srv/myth/playerdata srv/vexbot_settings.json srv/vexbot_paths.json; cp -r pack srv/myth/datapacks/myth
cd srv; (nohup java -Xmx1700M -jar fabric.jar nogui > run.log 2>&1 &); for i in $(seq 90); do grep -q 'Done (' run.log && break; sleep 1; done; sleep 2
grep -iE "error|unknown|incorrect|whilst" run.log | cut -c1-240 | head -12; grep 'Done (' run.log | cut -c1-120
