#!/bin/bash
# The stills of 4.4 and 4.9 on 100 Feet Road. Use: street_views.sh <folder with k44, k49a, k49b, k49c .blend> <percent> <samples> [names]
# Scenes: UL_PLACE=onekm build_ulsoor.py; k44 = the defaults; k49a UL_KMLINE=0 UL_LOAD=1.8 UL_BUNCH=.6; k49b UL_LANES=4 UL_LOAD=.7 UL_KMLINE=0 UL_BUNCH=.2; k49c UL_LANES=4 UL_LOAD=2.4 UL_KMLINE=0 UL_BUNCH=.6
# View = x, y, height over the lake level, heading (0 = north), pitch (+ = down), lens. 4.4: road (natural colours), rising, drone, then closer with the two-wheelers in red
R="$(cd "$(dirname "$0")" && pwd)"; W="$1"; PC=$2; SP=$3; shift 3; export UL_BLOCK=street_block.py UL_FOG=.5 UL_EXP=${UL_EXP:-.05} UL_CPU=${UL_CPU:-4}
go(){ nice -n 10 blender -b "$W/$1.blend" --python "$R/render_still.py" -- "$W/p.png" hard $SP $PC 2>&1 | grep -E "Error|rror:|line [0-9]|wheels|fronts:"; }
for k in ${@:-44_1 44_2 44_3 44_4 49_1 49_2 49_3}; do
  case $k in
    44_1) ST_RED=0   ST_EYE=-5260,2150 ST_ALL=1 ST_FRONTS=320 UL_VIEWS="$k:-5263.3,2303.3,-1.6,2,-3,24" go k44;;
    44_2) ST_RED=0   ST_EYE=-5260,2150 ST_ALL=1 ST_FRONTS=320 UL_VIEWS="$k:-5260.5,2150,14,1,8,28" go k44;;
    44_3) ST_RED=0   ST_EYE=-5260,2150 ST_ALL=1 ST_FRONTS=320 UL_VIEWS="$k:-5258,1900,78,359.5,11.5,40" go k44;;
    44_4) ST_RED=.85 ST_EYE=-5260,2150 ST_ALL=1 ST_FRONTS=320 UL_VIEWS="$k:-5259,2010,34,359.5,10.5,34" go k44;;
    49_1) ST_RED=0 ST_EYE=-5257,2108 UL_VIEWS="$k:-5257,2108,17,359.5,8.5,32" go k49a;;
    49_2) ST_RED=0 ST_EYE=-5257,2108 UL_VIEWS="$k:-5257,2108,17,359.5,8.5,32" go k49b;;
    49_3) ST_RED=0 ST_EYE=-5257,2108 UL_VIEWS="$k:-5257,2108,17,359.5,8.5,32" go k49c;;
  esac
done
