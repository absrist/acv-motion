#!/bin/bash
# build both Innonde Haadu pages (run from hf-kk)
export PYTHONIOENCODING=utf-8; N=innonde-haadu
python shared/song_innonde.py > /dev/null && python shared/build_lyric.py $N && python shared/over_innonde.py $N && python shared/build_lyric.py $N --short $N-short && python shared/over_innonde.py $N-short short
