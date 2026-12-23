# push the pack into the running client world and reload
cd /home/claude/myth && cat src/story_a.py src/story_b.py src/story_c.py > src/story.py && python3 src/story.py && S="/home/claude/mc/game/saves/Kingsfall SMP/datapacks/myth" && rm -rf "$S" && cp -r pack "$S"; cd /home/claude/mc && python3 xi.py cmd "/reload" sleep 8
