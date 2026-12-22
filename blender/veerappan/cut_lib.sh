# Shared by the review cuts (22 Dec 2026, Mac): seg = picture + layers, still = a PNG held, black. Source it. Needs W (segment folder).
A="$HOME/ACViO/Veerappan - The Man The Forest Hid"; G="$A/05 Videos/Graphics"; C10="$G/CH10 final v2"; V3="$C10/Overlays v3"; O="$A/10 Exports/Review Drafts"; SHEETS="$A/03 Storyboard/Review sheets"
TAG="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ENC="-an -r 24 -c:v libx264 -crf 15 -preset medium -tune grain -pix_fmt yuv420p $TAG -video_track_timescale 24000"
count() { ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$1"; }
seg() {  # seg <id> <frames> <picture> [layers bottom to top; a layer written as mask:<file> loses its top right corner (the day counter)]
  local id=$1 n=$2 i=0 in=() fc="" m l; shift 2
  for l in "$@"; do m=""; case "$l" in mask:*) l="${l#mask:}"; m=",format=yuva444p10le,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(gt(X,1300)*lt(Y,200),0,alpha(X,Y))'";; esac
    [ -f "$l" ] || { echo "STOP $id: missing $l"; return 1; }; in+=(-i "$l")
    if [ $i = 0 ]; then fc="[0]scale=1920:1080[v0]"; else fc="$fc;[$i]null$m[l$i];[v$((i-1))][l$i]overlay=eof_action=pass:format=auto[v$i]"; fi; i=$((i+1)); done
  ffmpeg -v error -y "${in[@]}" -filter_complex "$fc;[v$((i-1))]setsar=1[o]" -map "[o]" -frames:v $n $ENC "$W/$id.mp4" && echo "$id $(count "$W/$id.mp4") of $n"; }
still() {  # still <id> <frames> <png>
  ffmpeg -v error -y -loop 1 -framerate 24 -i "$3" -vf "scale=1920:1080:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1" -frames:v $2 $ENC "$W/$1.mp4" && echo "$1 $(count "$W/$1.mp4") of $2"; }
finish() {  # finish <tmp file> <name> <frames>: right length, never over an old cut, plus a 720p copy
  [ "$(count "$1")" = "$3" ] || { echo "STOP: $(count "$1") frames, not $3"; return 1; }; [ -f "$O/$2.mp4" ] && { echo "STOP: $2 exists"; return 1; }
  mv -n "$1" "$O/$2.mp4"; ffmpeg -v error -n -i "$O/$2.mp4" -vf scale=1280:-2 -c:v libx264 -crf 21 -preset fast -pix_fmt yuv420p $TAG -movflags +faststart "$O/$2_720p.mp4"; echo "ALL OK $2 $3 frames $(date '+%F %T')"; }
