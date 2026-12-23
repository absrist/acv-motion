#!/bin/bash
# build both Volume Kammi Maadi pages (run from hf-kk)
export PYTHONIOENCODING=utf-8; N=volume-kammi
python shared/song_volume.py && python shared/build_lyric.py $N && python shared/over_volume.py $N && python shared/build_lyric.py $N --short $N-short && python shared/over_volume.py $N-short short
