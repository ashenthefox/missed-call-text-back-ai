cd /home/claude/work/zd2
for i in $(seq -w 1 30); do
  unzip -o -q /mnt/user-data/uploads/02-How-Splinters-Get-Unstuck-yGw0nhlUtkQ.zip "$i-*" -d in
  python3 deepvid.py $i >> out/run.log 2>&1
  /home/claude/work/venv_tts/bin/python deepaud.py $i >> out/run.log 2>&1
  rm -f in/$i-*.webm
done
echo ALLDONE >> out/run.log
