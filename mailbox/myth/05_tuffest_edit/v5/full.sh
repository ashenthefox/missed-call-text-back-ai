cd /home/claude/tuff/v5; rm -f p1.mp4 p2.mp4 full.txt; F=$(python3 -c "from edl import T;print(int(T*60))"); M=$((F*50/100)); echo frames $F split $M
python3 render.py p1.mp4 0 $M > r1.txt 2>&1 &
python3 render.py p2.mp4 $M $F > r2.txt 2>&1 &
wait; cat r1.txt r2.txt; printf "file p1.mp4\nfile p2.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i final3.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart tuffest5.mp4
ffprobe -v error -count_packets -show_entries format=duration,size:stream=codec_name,width,height,avg_frame_rate,nb_read_packets -of default=nw=1 tuffest5.mp4; echo FINISHED
