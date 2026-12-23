# sheet.sh clip out.jpg every_n_seconds cols rows
nice -n 10 ffmpeg -v error -y -skip_frame nokey -i /home/claude/film/raw/$1.mkv -vf "select='isnan(prev_selected_t)+gte(t-prev_selected_t,$3)',scale=480:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,tile=$4x$5" -fps_mode vfr -frames:v 1 -q:v 4 $2
