#!/bin/sh
# cały film „zero” od scenariusza do final.json i dźwięku (z folderu studio)
set -e
python3 projects/zero/make_story.py; npx tsx scripts/build-video.ts projects/zero; python3 projects/zero/napisy.py; python3 projects/zero/dzwiek.py
