#!/bin/bash
# Veerappan_ch02-ch08_ready_shots_cut_v2 (PC, 23 Dec 00:07): as v1, but calendars S09a and S09c are split so the dates run forward. Mac only.
# II: S09a 0-83 + hold 20, S06, S07, S09a 84-191, S08.   V: S09c 0-91 + hold 24, S10, S09c 92-191.   All other pieces are v1's segments.
cd "$(dirname "$0")"; . ./cut_lib.sh; V1="$A/05 Videos/Blender/_ch02-ch08_ready_shots_cut_v1_segments"; W="$A/05 Videos/Blender/_ch02-ch08_ready_shots_cut_v2_segments"; mkdir -p "$W"; FG="$C10/Full graphics"
part() {  # part <id> <first> <end, not included> <hold frames> <file>
  local n=$(($3-$2+$4)); ffmpeg -v error -y -i "$5" -vf "trim=start_frame=$2:end_frame=$3,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop=$4,setsar=1" -frames:v $n $ENC "$W/$1.mp4" && echo "$1 $(count "$W/$1.mp4") of $n"; }
CA="$FG/CH10_S09a_calendar-the-first-trips_v2.mp4"; CC="$FG/CH10_S09c_calendar-nagappa-escapes_v2.mp4"
part S09a1 0 84 20 "$CA" & part S09a2 84 192 0 "$CA" & part S09c1 0 92 24 "$CC" & part S09c2 92 192 0 "$CC" & wait
t=0; : > "$W/list.txt"; : > "$W/starts.txt"
for s in c2 S09a1 S06 S07 S09a2 S08 c3 c4 S09b c5 S09c1 S10 S09c2 c6 S09d S11 c7 S13 S14 S15 hole c8 S12; do p="$V1/$s.mp4"; [ -f "$W/$s.mp4" ] && p="$W/$s.mp4"; [ -f "$p" ] || { echo "STOP: missing $s"; exit 1; }
  echo "file '$p'" >> "$W/list.txt"; echo "$t $s" >> "$W/starts.txt"; t=$((t+$(count "$p"))); done
cat "$W/starts.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy -movflags +faststart "$W/_tmp.mp4" && finish "$W/_tmp.mp4" Veerappan_ch02-ch08_ready_shots_cut_v2 $t
