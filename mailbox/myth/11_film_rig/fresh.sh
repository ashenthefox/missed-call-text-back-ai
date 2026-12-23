# fresh copy of the v3 pack, as a player would install it
cd /home/claude/film; rm -rf z game/saves/* ; mkdir -p z; unzip -qo "/home/claude/out/drive/MYTH Map Pack v3.zip" -d z
S=$(find z -type d -name "Kingsfall SMP" | head -1); cp -r "$S" game/saves/
for d in vexbot_skins vexbot_teamskins; do s=$(find z -type d -name $d | head -1); rm -rf game/$d; cp -r "$s" game/; done; rm -rf z; ls game game/saves
