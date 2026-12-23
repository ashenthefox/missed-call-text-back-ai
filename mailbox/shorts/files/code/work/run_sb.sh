#!/bin/bash
cd /home/claude/work; source venv/bin/activate
for r in "147 206" "277 340" "482 550" "746 868"; do set -- $r; python3 scripts/short_bulb.py anim out/sb_frames 540 960 4 $1 $2 >> out/sb_render2.log 2>&1; done
echo ALLDONE >> out/sb_render2.log
