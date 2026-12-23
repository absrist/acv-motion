#!/bin/bash
cd "$(dirname "$0")"; while pgrep -qf "blender -b"; do sleep 1; done
bash still.sh s03_footprints v1 1920x1080 128 start,end; bash still.sh s10_elephant v2 1920x1080 96 start,235,end; bash hut_stills.sh; echo done > logs/queue_done
