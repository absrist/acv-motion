#!/bin/bash
# build both Yenne Hodedmele pages (run from hf-kk)
export PYTHONIOENCODING=utf-8; N=yenne-hodedmele
python shared/song_yenne.py && python shared/build_lyric.py $N && python shared/over_yenne.py $N && python shared/build_lyric.py $N --short $N-short && python shared/over_yenne.py $N-short short
