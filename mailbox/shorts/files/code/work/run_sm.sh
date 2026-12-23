#!/bin/bash
cd /home/claude/work; source venv/bin/activate
for r in "25 62" "205 262" "465 522" "615 673"; do set -- $r; python3 scripts/short_manhole.py anim out/sm_frames 540 960 4 $1 $2 >> out/sm_render2.log 2>&1; done
echo ALLDONE >> out/sm_render2.log
