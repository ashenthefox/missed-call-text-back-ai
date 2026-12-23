#!/bin/bash
cd /home/claude/work; source venv/bin/activate
VO_DIR=vo19 python3 scripts/short_can.py anim out/can_frames 540 960 4 >> out/can_render.log 2>&1
echo ALLDONE >> out/can_render.log
