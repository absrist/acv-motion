#!/bin/bash
# build both Sari Andlu pages (run from hf-kk)
export PYTHONIOENCODING=utf-8; N=sari-andlu
python shared/song_sari.py && python shared/build_lyric.py $N && python shared/over_sari.py $N && python shared/build_lyric.py $N --short $N-short && python shared/over_sari.py $N-short short
