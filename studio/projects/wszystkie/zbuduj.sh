#!/bin/sh
# cały film „wszystkie” od scenariusza do final.json i dźwięku (z folderu studio)
set -e
P=projects/wszystkie
python3 projects/pierwszy/efekty.py; python3 scripts/aury_efekty.py; python3 scripts/aury_przerwy.py $P; python3 $P/make_story.py; npx tsx scripts/build-video.ts $P; python3 scripts/aury_napisy.py $P; [ -n "$BEZ_DZWIEKU" ] || python3 scripts/aury_dzwiek.py $P
