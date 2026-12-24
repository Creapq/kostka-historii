#!/bin/sh
# cały film „pierwszy” od scenariusza do final.json i dźwięku (z folderu studio)
set -e
python3 projects/pierwszy/efekty.py; python3 projects/pierwszy/przerwy.py; python3 projects/pierwszy/make_story.py; npx tsx scripts/build-video.ts projects/pierwszy; python3 projects/pierwszy/napisy.py; python3 projects/pierwszy/dzwiek.py
