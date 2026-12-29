#!/bin/sh
# Commit and push the parts 1 to LIVE: sh scripts/publish.sh "message". Adds only files of this step, never the parts in work.
set -e
live=$(grep -oE '^LIVE = [0-9]+' scripts/config.py | grep -oE '[0-9]+')
for n in $(seq 1 "$live"); do k=$(printf %02d "$n"); git add data/part-$k.he.txt data/part-$k.en.txt data/part-$k.notes.json data/brescia/$k.json; done 2>/dev/null
git add data/titles.json data/pictures.json data/ed_notes.he.json data/ed_notes.en.json data/he_all.json scripts/*.py scripts/publish.sh README.md BRIEF.md RESEARCH.md BACKGROUND.md docs/style.css 2>/dev/null
[ -f data/ids.json ] && git add data/ids.json 2>/dev/null
git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git push -q origin main
git log --oneline -1
