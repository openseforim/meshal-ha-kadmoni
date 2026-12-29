"""Build the Meshal ha-Kadmoni reader: docs/part-NN.html, docs/index.html, docs/corrections.html, docs/work.json.

Usage: py -3.13 -I scripts/build_site.py              the whole reader
       py -3.13 -I scripts/build_site.py --show NN    print the Hebrew of part NN as the build sees it
       py -3.13 -I scripts/build_site.py --check NN   check part NN (counts, note calls, ⚠ marks); writes no file
The builder is in the build kit (openseforim/kit, module oskit.play: its first lines describe the files in data/ and the settings).
The gates are its "acts" and the parts its "scenes". The Hebrew comes from scripts/extract_hebrew.py: run that first.
"""
import csv
import json
import re
import shutil
import struct
import sys
import tempfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402
from oskit import oslib, play  # noqa: E402


def print_picture_rows(t):
    """For scripts/merge_parts.py: the ID, the image number and the words of each row with the words of a picture."""
    for m in re.finditer(r'<div class="row" id="(h\d+)" data-label="[^"]*words of a picture[^"]*">.*?<p class="en">(.*?)</p>.*?</div>', t):
        page = re.findall(r">image (\d+)</a>", t[:m.end()])[-1]
        words = re.sub(r"<[^>]+>", "", m[2]).replace("\n", " ")
        print(m[1], page, words, sep="\t")


def add_pictures(t, stem, docs):
    """Put each woodcut under the row with its words (data/pictures.json: the ID of the row -> docs/figures/<name>.png)."""
    pics = json.loads((ROOT / "data" / "pictures.json").read_text(encoding="utf-8")).get(stem, {})
    seen, before = [], []

    def one(m):
        seen.append(m[2])
        if m[2] not in pics:
            sys.exit(f"{stem}: no picture in data/pictures.json for the words of a picture in row {m[2]}")
        words = re.sub(r'<a class="(?:ed|warn)".*?</a>|<span class="ref">.*?</span>', "", m[3])
        words = " ".join(re.sub(r"<[^>]+>", "", words).replace(" :", ":").split())
        if not pics[m[2]]:              # "": the words go on in the next row, and the picture stands there
            before.append(words)
            return m[1]
        words = " ".join([*before, words])
        before.clear()
        name = f"figures/{pics[m[2]]}.png"
        w, h = struct.unpack(">II", (docs / name).read_bytes()[16:24])
        return (f'{m[1]}\n<figure class="fig{" tall" if h > w else ""}"><img src="{name}" alt="Woodcut. {escape(words)}" width="{w}" height="{h}" loading="lazy"></figure>')
    t = re.sub(r'(<div class="row" id="(h\d+)" data-label="[^"]*words of a picture[^"]*">.*?<p class="en">(.*?)</p>.*?</div>)', one, t)
    if set(seen) != set(pics):
        sys.exit(f"{stem}: data/pictures.json names rows that are not the words of a picture: {sorted(set(pics) - set(seen))}")
    return t


def numbers(t):
    """{ID of a note: the number on the page}: B3 for 5503, a reading of the Brescia edition; the notes from the press's list count in the order of the page
    (their IDs are lasting, so a note that was added later has a high one: data/press_notes.json)."""
    ids = list(dict.fromkeys(re.findall(r'<a class="ed" href="#e(\d+)"', t)))
    own = [n for n in ids if int(n) % 1000 < 500]
    return {**{n: str(k) for k, n in enumerate(own, 1)}, **{n: f"B{int(n) % 1000 - 500}" for n in ids if n not in own}}


def sort_notes(t, num_of):
    """The notes on the print in the order of their numbers, the press's first."""
    def one(m):
        rows = re.findall(r'<li id="e\d+".*?</li>', m[2], flags=re.S)
        rows.sort(key=lambda r: ((b := num_of[re.search(r'id="e(\d+)"', r)[1]]).startswith("B"), int(b.lstrip("B"))))
        return m[1] + "\n".join(rows) + m[3]
    return re.sub(r'(<ul class="notes ednotes">\n)(.*?)(\n</ul>)', one, t, flags=re.S)


class Builder(play.Builder):
    def fmt_en(self, text):
        return re.sub(r"\*([^*<>]+)\*", r"<i>\1</i>", super().fmt_en(text))

    def verse_label(self, h, n, page):
        return f"Part {h['scene']}, row {n} (image {page})"

    def block_label(self, h, kind, page):
        return f"Part {h['scene']}, {'words of a picture' if kind == 'stage' else 'heading'} (image {page})"

    def part_page(self, num, *args, **kw):
        n = super().part_page(num, *args, **kw)
        f = self.docs / f"part-{num:02d}.html"
        if kw.get("write", True):
            t = f.read_text(encoding="utf-8")
            poems = iter([h["poem"] for h in self.hebrew_blocks(*C.PARTS[num][2:])])
            t = re.sub(r'<section class="blk (\w+)', lambda m: f'<section class="blk {m[1]}{" poem" if next(poems) else ""}', t)
            t = re.sub(r'data-scan-img="scans/p(\d+)\.jpg" data-scan-label="p\. (\d+)"',
                       lambda m: f'data-scan-img="{C.SCAN_IMG.format(int(m[1]))}" data-scan-label="image {m[2]}"', t)
            t = re.sub(r'(<a class="pg"[^>]*>)p\. (\d+)</a>', r"\1image \2</a>", t)
            # the scan label stands before the Hebrew of the row, as in the other readers (owner, 29-Dec-2026)
            t = re.sub(r'(<p class="he"[^>]*>)((?:(?!</p>).)*?)(<a class="pg"[^>]*>[^<]*</a>)', r"\1\3 \2", t)
            num_of = numbers(t)
            t = sort_notes(t, num_of)
            t = re.sub(r'(class="ed" href="#e)(\d+)("[^>]*>)\d+</a>', lambda m: f"{m[1]}{m[2]}{m[3]}{num_of[m[2]]}</a>", t)
            t = re.sub(r'(<a class="back" href="#c\d+"[^>]*><b>)(\d+)</b>', lambda m: f"{m[1]}{num_of[m[2]]}</b>", t)
            t = re.sub(r"note (\d+) on the print", lambda m: f"note {num_of[m[1]]} on the print", t)
            t = t.replace("<h2>Uncertain renderings</h2>", "<h2>Uncertain renderings and word plays</h2>")
            if "--rows" in sys.argv:
                return print_picture_rows(t)
            f.write_text(add_pictures(t, f.stem, self.docs), encoding="utf-8")
        return n

    def index_page(self):
        super().index_page()
        f = self.docs / "index.html"
        t = f.read_text(encoding="utf-8")
        assert t.count("<article>") == 1
        f.write_text(t.replace("<article>", f"<article>\n<h2>Before you read</h2>\n<p>{C.BEFORE}</p>"), encoding="utf-8")
        self.corrections_page()

    def corrections_page(self):
        """docs/corrections.html and docs/corrections.tsv: the press's table of the places that it corrected or compared."""
        src = self.root / "source" / "Mashal-HaKadmoni-corrections.tsv"
        with src.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f, delimiter="\t"))[1:]
        x = lambda s: escape(s, quote=False)  # noqa: E731
        he = lambda s: f'<td lang="he" dir="rtl">{x(s)}</td>' if re.search("[\u05d0-\u05ea]", s) else f"<td>{x(s)}</td>"  # noqa: E731
        body = "\n".join(f'<tr id="k{k}"><td><a href="{C.SCAN.format(int(p))}">{p}</a></td><td>{line}</td>{he(old)}{he(new)}{he(bres)}<td>{x(kind)}</td><td>{x(done)}</td><td>{x(remark)}</td></tr>'
                         for k, (p, line, kind, old, new, remark, bres, done) in enumerate(rows, 1))
        page = oslib.HEAD_LINES.format(title=f"Corrections of the Venice print — {C.SHORT}") + f"""<header class="chapter">
<nav class="crumb" aria-label="Parts"><span><a href="index.html">All parts</a> · Corrections</span></nav>
<p class="title-he" lang="he" dir="rtl">{C.TITLE_HE}</p>
<h1>Corrections: Baal Shem Tov House Press</h1>
<p class="sub">{len(rows)} places of the Venice print of about 1546, compared with the first edition, Brescia about 1491</p>
</header>
<article class="bgnote">
<p>This list is the work of <a href="{C.PRESS}">Baal Shem Tov House Press</a>, whose Hebrew text this reader uses, and is published here with its permission
(<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>). "Image" is the image of the Library of Congress's scan, and opens it; "line" counts the printed
lines of that page. The same list as a table: <a href="corrections.tsv" download>corrections.tsv</a>.</p>
<p>The reader has another reading in two places, where words that are worn in the Library's copy are clear in another copy,
<a href="https://hebrewbooks.org/45890">HebrewBooks 45890</a>: image 62, line 25, בגלוי, "openly"; and image 118, line 20, ויהיה, as in the first edition.</p>
<div class="tablewrap"><table>
<thead><tr><th>Image</th><th>Line</th><th>Venice</th><th>The text</th><th>Brescia</th><th>Kind</th><th>Decision</th><th>Remark</th></tr></thead>
<tbody>
{body}
</tbody></table></div>
</article>
<footer><nav class="crumb foot" aria-label="Parts"><span><a href="index.html">All parts</a></span></nav></footer>
</body>
</html>
"""
        (self.docs / "corrections.html").write_text(page, encoding="utf-8")
        shutil.copyfile(src, self.docs / "corrections.tsv")
        print(f"wrote docs/corrections.html: {len(rows)} places")


B = Builder(ROOT, C)

if __name__ == "__main__":
    if "--rows" in sys.argv:        # --rows NN: the rows with the words of a picture; writes nothing in docs
        with tempfile.TemporaryDirectory() as d:
            B.docs = Path(d)
            notes = [json.loads((B.data / f"ed_notes.{x}.json").read_text(encoding="utf-8")) for x in ("he", "en")]
            notes[1].update(B.extra["ed"])
            sys.stdout.reconfigure(encoding="utf-8")
            B.part_page(int(sys.argv[2]), *notes)
        sys.exit()
    B.run()
