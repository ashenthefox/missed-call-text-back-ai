cd /home/claude/work/zd3
for i in $(seq -w 1 30); do
  unzip -o -q /mnt/user-data/uploads/02-How-Splinters-Get-Unstuck-yGw0nhlUtkQ.zip "$i-*" -d in
  python3 sent.py $i >> sh/run.log 2>&1
  rm -f in/$i-*.webm
done
echo ALLDONE >> sh/run.log
