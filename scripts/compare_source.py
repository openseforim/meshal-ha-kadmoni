"""Is the whole source text in the reader? Compares the Hebrew letters of source/Mashal-HaKadmoni-text.txt with the Hebrew rows of the built pages
docs/part-NN.html: every run of five words of the source must stand in the pages. Prints the runs that do not.
  py -3.13 -X utf8 -I scripts/compare_source.py"""
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import extract_hebrew as E  # noqa: E402


def letters(t):
    return re.sub("[^\u05d0-\u05ea ]", "", re.sub(r"\s+", " ", t))


src = [(p, n, w) for p, n, t in E.source_lines() for w in letters(t).split()]
page = ""
for f in sorted((ROOT / "docs").glob("part-*.html")):
    soup = BeautifulSoup(f.read_text(encoding="utf-8"), "lxml")
    for p in soup.select("p.he"):
        for a in p.select("a"):
            a.decompose()
        page += letters(p.get_text()).replace(" ", "")
missing = [(src[i][0], src[i][1], " ".join(w for _, _, w in src[i:i + 5])) for i in range(len(src) - 4) if "".join(w for _, _, w in src[i:i + 5]) not in page]
print(f"{len(src)} words in the source, {len(missing)} runs of five words are not in the pages")
for m in missing[:60]:
    print(*m)
