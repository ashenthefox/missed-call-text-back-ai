cd /home/claude/tuff; rm -f p1.mp4 p2.mp4; F=$(python3 -c "from edl import T;print(int(T*60))"); M=$((F*52/100))
python3 render.py p1.mp4 0 $M > r1.txt 2>&1 &
python3 render.py p2.mp4 $M $F > r2.txt 2>&1 &
wait; cat r1.txt r2.txt; printf "file p1.mp4\nfile p2.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i final.wav -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 48M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -shortest -movflags +faststart tuffest.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,avg_frame_rate -of default=nw=1 tuffest.mp4; echo FINISHED
