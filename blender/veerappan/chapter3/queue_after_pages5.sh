#!/bin/bash
# Chapter V's 2 pages, after every other waiting job.
cd "$(dirname "$0")"; while ps -axo command | grep -q "^[^ ]*Blender -b\|^bash queue_ch03_v[2345]\|^bash queue_ch03_draft\|^bash queue_after_draft3"; do sleep 20; done
bash ../../../hf-veerappan/render_ch05_pages_mac.sh
