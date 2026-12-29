#!/bin/sh
# Commit and push a change of the reader: sh scripts/publish.sh "message". Adds the files of the reader by name, never reports/ or a work file.
set -e
git add data/part-*.he.txt data/part-*.en.txt data/part-*.notes.json data/brescia/*.json \
  data/titles.json data/pictures.json data/press_notes.json source/*.txt source/*.tsv data/ed_notes.he.json data/ed_notes.en.json data/he_all.json \
  scripts/*.py scripts/publish.sh README.md BRIEF.md RESEARCH.md BACKGROUND.md .gitignore docs/style.css
if [ -f data/ids.json ]; then git add data/ids.json; fi
git commit -q -m "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git push -q origin main
git log --oneline -1
