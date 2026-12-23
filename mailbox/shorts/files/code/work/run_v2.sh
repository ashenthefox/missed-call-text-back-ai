#!/bin/bash
cd /home/claude/work; source venv/bin/activate
for r in "25 55" "206 530" "590 690"; do set -- $r; python3 scripts/short_hydrant_v2.py anim out/sh2_new 540 960 4 $1 $2 >> out/v2_render.log 2>&1; done
echo ALLDONE >> out/v2_render.log
