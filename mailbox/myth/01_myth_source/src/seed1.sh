s=$1; d=/tmp/sd$s; rm -rf $d; mkdir -p $d; cd $d; ln -s /home/claude/myth/srv/libraries libraries; ln -s /home/claude/myth/srv/versions versions; cp -r /home/claude/myth/srv/{fabric.jar,eula.txt,.fabric} . 2>/dev/null
printf "level-seed=$s\nserver-port=$((26000+s%3000))\nonline-mode=false\nview-distance=4\nmax-tick-time=-1\nserver-ip=127.0.0.1\n" > server.properties
mkfifo in; (sleep 600 > in & echo $! > slp); timeout 150 java -Xmx1400M -jar fabric.jar nogui < in > l.txt 2>&1 &
for i in $(seq 90); do grep -q 'Done (' $d/l.txt 2>/dev/null && break; sleep 1; done; sleep 1
for c in "locate structure minecraft:trial_chambers" "locate biome minecraft:plains" "locate biome minecraft:meadow" "locate biome #minecraft:is_mountain" "locate biome #minecraft:is_ocean" "locate biome #minecraft:is_forest" "locate biome minecraft:cherry_grove" stop; do echo "$c" > $d/in; done
for i in $(seq 60); do grep -q 'All dimensions are saved' $d/l.txt && break; sleep 1; done
kill $(cat $d/slp) 2>/dev/null; sleep 1
(echo "== $s"; grep -E "nearest|Could not|unexpected" $d/l.txt | sed 's/.*INFO\]: //') ; rm -rf $d
