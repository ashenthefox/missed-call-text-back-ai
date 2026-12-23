#!/bin/bash
cd /home/claude/work; source venv/bin/activate
VO_DIR=vo20 python3 scripts/short_citicorp.py anim out/cit_frames 540 960 4 >> out/cit_render.log 2>&1
echo ALLDONE >> out/cit_render.log
