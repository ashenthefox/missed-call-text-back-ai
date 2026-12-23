while pgrep -f "run_all.py /home/claude/shoe/final" >/dev/null; do sleep 3; done
echo CHAIN >> /home/claude/shoe/final.log
exec python3 /home/claude/shoe/run_all.py /home/claude/shoe/final 540 960 3 S2a,S2b,S2c,S2d,S3,S3b,S5,S7,S7b
