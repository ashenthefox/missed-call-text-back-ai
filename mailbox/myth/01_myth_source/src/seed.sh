# try seeds: print spawn biome proximity + trial chamber distance
cd /home/claude/myth; mkdir -p seeds
i=0
for s in "$@"; do
 d=/tmp/seed$s; rm -rf $d; mkdir -p $d; cd $d; ln -s ../../home/claude/myth/srv/libraries libraries; ln -s ../../home/claude/myth/srv/versions versions; cp ../../home/claude/myth/srv/{fabric.jar,eula.txt} . 2>/dev/null
 ln -s /home/claude/myth/srv/.fabric .fabric 2>/dev/null
 printf "level-seed=$s\nserver-port=$((26000+RANDOM%2000))\nonline-mode=false\nview-distance=4\nmax-tick-time=-1\nserver-ip=127.0.0.1\n" > server.properties
 (echo "locate structure minecraft:trial_chambers"; echo "locate biome minecraft:plains"; echo "locate structure minecraft:village_plains"; echo "locate biome #minecraft:is_mountain"; echo "locate biome #minecraft:is_ocean";echo "locate biome #minecraft:is_forest"; echo seed; echo stop) | timeout 100 java -Xmx1500M -jar fabric.jar nogui > l.txt 2>&1
 echo "== $s"; grep -E "nearest|Could not|spawn" l.txt | sed 's/.*INFO\]: //' 
done
