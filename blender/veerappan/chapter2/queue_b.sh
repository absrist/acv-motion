#!/bin/bash
cd "$(dirname "$0")"; while pgrep -qf "queue_1323|blender -b"; do sleep 1; done; bash still.sh s03_footprints v1 1920x1080 128 start,end; echo done > logs/queue_b_done
