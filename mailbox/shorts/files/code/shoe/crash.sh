# $1 = label ; env passes through
for k in 1 2 3; do n=$(/home/claude/work/venv/bin/python -I shoefox.py stills 270 480 2 S5b:.1,.13,.16,.19,.22,.25,.28,.31,.34,.37 2>&1 | grep -c STILL); echo "$1 run$k frames $n/10"; done
