#!/bin/sh
# cały film „nikt” od scenariusza do final.json i dźwięku (z folderu studio)
set -e
python3 projects/nikt/efekty.py; python3 projects/nikt/przerwy.py; python3 projects/nikt/make_story.py; npx tsx scripts/build-video.ts projects/nikt; python3 projects/nikt/napisy.py; python3 projects/nikt/dzwiek.py
