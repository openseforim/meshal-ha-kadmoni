"""Merge finished parts: py -3.13 -X utf8 -I scripts/merge_parts.py 5 6 7 [--write]
Takes the title from reports/titles.tsv (part, title, subtitle)
and finds the figure of each row with the words of a picture (in the order of the book; the image number confirms it). Prints what it does; --write saves."""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
parts = [int(a) for a in sys.argv[1:] if a.isdigit()]
write = "--write" in sys.argv


def load(n): return json.loads((ROOT / "data" / n).read_text(encoding="utf-8"))


def save(n, d):
    if write:
        (ROOT / "data" / n).write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


titles = load("titles.json")
f = ROOT / "reports" / "titles.tsv"
for line in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
    k, a, b = line.split("\t")
    if int(k) in parts:
        titles[f"{int(k):02d}"] = [a, b]
for p in parts:
    k = f"{p:02d}"
    if not (ROOT / "reports" / f"part-{k}.review.md").exists():
        sys.exit(f"part {k}: no report of a reviewer")
    print(k, titles.get(k, "NO TITLE"), "" if (ROOT / "data" / "brescia" / f"{k}.json").exists() else "NO FILE IN data/brescia")
save("titles.json", titles)
pics = load("pictures.json")
figures = sorted((x.stem for x in (ROOT / "docs" / "figures").glob("p*.png")), key=lambda x: [int(y) for y in x[1:].split("-")])
for p in parts:                 # give the parts in order: the figures are taken one after another
    out = subprocess.run([sys.executable, "-X", "utf8", "-I", str(ROOT / "scripts" / "build_site.py"), "--rows", str(p)], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=60)
    if out.returncode:
        sys.exit(out.stderr or out.stdout)
    first = tuple(C.STARTS[p][1:])[0]
    used = {x for k, v in pics.items() if k != f"part-{p:02d}" for x in v.values()}
    left, got = [x for x in figures if x not in used and int(x[1:].split("-")[0]) >= first], {}
    rows = [x.split("\t") for x in out.stdout.splitlines() if re.match(r"h\d+\t", x)]
    ids = {r[0] for r in rows}
    for rid, page, words in rows:
        if f"h{int(rid[1:]) + 1}" in ids:       # two rows of words, one picture: it stands after the second
            got[rid] = ""
            continue
        name = left.pop(0)      # the mark of a new image can stand after the row: the figure is on this image or on the next
        ok = int(name[1:].split("-")[0]) - int(page) in (0, 1)
        print("  ", rid, name, "" if ok else f"??? THE ROW IS ON IMAGE {page}", words[:70])
        got[rid] = name
    if got:
        pics[f"part-{p:02d}"] = got
save("pictures.json", pics)
