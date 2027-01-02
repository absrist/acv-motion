#!/bin/bash
# fin.sh <project> <wav> <offset> <len> <outfile> <short 0/1> <sheet> : master sound from the WAV, then checks
P=/c/Users/ACV/Documents/ACV-CLAUDE-Tools/motion/hf-kk/$1/renders/$1.mp4; W="$2"; O="$5"
L="aresample=192000,alimiter=limit=${LIM:-0.84}:level=false:attack=2:release=60,aresample=48000"; F="-af $L"; [ "$6" = 1 ] && F="-af afade=t=in:d=0.03,afade=t=out:st=$(awk "BEGIN{print $4-1.25}"):d=1.25,$L"
ffmpeg -v error -y -i "$P" -ss $3 -t $4 -i "$W" -map 0:v -map 1:a -c:v copy $F -c:a aac -b:a 320k -movflags +faststart -t $4 "$O" || exit 1
( ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,pix_fmt -of csv=p=0 "$O"; ls -la "$O" | awk '{print $5}' ) &
ffmpeg -hide_banner -nostats -i "$O" -vf scale=320:-2,blackdetect=d=0.03:pix_th=0.08,freezedetect=n=0.0005:d=1.5 -an -f null - 2>&1 | grep -E "black_start|freeze_(start|duration)" | cut -c1-140 &
ffmpeg -hide_banner -nostats -i "$O" -vn -af silencedetect=n=-50dB:d=0.4,ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "silence_|I:  |Peak:" | tail -8 &
N=$([ "$6" = 1 ] && echo 12 || echo 24); C=$([ "$6" = 1 ] && echo 6 || echo 6); X=$([ "$6" = 1 ] && echo 300 || echo 320)
ffmpeg -v error -y -i "$O" -vf "fps=$N/$4,scale=$X:-2,tile=${C}x$((N/C))" -frames:v 1 "$7" &
wait
