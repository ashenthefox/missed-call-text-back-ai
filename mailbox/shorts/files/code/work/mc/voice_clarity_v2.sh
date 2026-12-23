#!/bin/bash
ffmpeg -hide_banner -loglevel error -y -i "$1" -af "\
highpass=f=80,\
equalizer=f=260:t=q:w=1.1:g=-3.5,\
equalizer=f=420:t=q:w=1.4:g=-1.5,\
equalizer=f=2800:t=q:w=1.0:g=4,\
equalizer=f=4800:t=q:w=1.3:g=2,\
aexciter=level_in=1:level_out=1:amount=1.6:drive=6:blend=0:freq=5000:ceil=14000,\
deesser=i=0.4:m=0.5:f=0.5,\
acompressor=threshold=-21dB:ratio=3:attack=12:release=140:makeup=4:knee=4,\
alimiter=limit=0.9" -ar 48000 "$2"
